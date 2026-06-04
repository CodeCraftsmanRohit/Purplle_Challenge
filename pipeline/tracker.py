"""
pipeline/tracker.py
Person detection + tracking for a single camera feed.
Uses YOLOv8 (detection) + ByteTrack (multi-object tracking).

Events emitted follow the official Purplle schema:
  - entry / exit                : person crossing the entry/exit line
  - zone_entered / zone_exited  : person entering/leaving a defined zone
  - queue_completed / queue_abandoned : billing-zone queue resolution events
  - staff_detected              : track flagged as probable staff (>10 min)
  - camera_processed            : summary event at end of video
"""

import cv2
import json
import time
import uuid
import random
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from loguru import logger
from ultralytics import YOLO

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    YOLO_MODEL, CONFIDENCE_THRESH, IOU_THRESH, CLASSES,
    DEVICE, TRACKER_CONFIG, ENTRY_LINE_Y_FRACTION,
    RE_ENTRY_COOLDOWN, STAFF_DWELL_THRESHOLD_SEC,
    ZONE_CONFIG, STORE2_ZONE_CONFIG,
    QUEUE_THRESHOLD, QUEUE_WINDOW_SEC,
    STORE_ID, STORE_CODE, STORE2_ID, STORE2_CODE,
    STORE2_CAMERA_CONFIG,
)

# ── Age-bucket helper ──────────────────────────────────────────────────────
_AGE_BUCKETS = [
    (18, 24, "18-24"),
    (25, 34, "25-34"),
    (35, 44, "35-44"),
    (45, 54, "45-54"),
    (55, 99, "55+"),
]

def _age_to_bucket(age: int) -> str:
    for lo, hi, label in _AGE_BUCKETS:
        if lo <= age <= hi:
            return label
    return "unknown"


def _infer_demographics(frame, x1, y1, x2, y2):
    """
    Lightweight demographic inference stub.
    In production this would call a dedicated age/gender model
    (e.g., InsightFace, DeepFace, or a custom MobileNet head).
    Here we return None values to be honest about detection limits,
    unless the crop is large enough to make a reasonable inference.

    Returns (gender_pred, age_pred, age_bucket, is_face_hidden).
    """
    w = x2 - x1
    h = y2 - y1
    box_area = w * h
    if frame is None or box_area < 2000:
        # Too small to infer reliably
        return None, None, None, True

    # Stub: in a real deployment, call your age/gender model here.
    # We return None to indicate "not detected" rather than fabricate values.
    return None, None, None, False


@dataclass
class ZoneState:
    """Tracks a single person's presence in a zone."""
    zone_id:   str
    zone_name: str
    zone_type: str
    is_revenue_zone: str
    enter_ts:  float          # video timestamp (seconds)
    hotspot_x: float = 0.0   # last known absolute pixel x
    hotspot_y: float = 0.0   # last known absolute pixel y


@dataclass
class TrackState:
    """State for a single tracked person."""
    track_id:   int
    camera:     str
    id_token:   str           # anonymized ID, e.g. "ID_60001"
    first_seen: float         # timestamp (seconds in video)
    last_seen:  float
    last_y:     Optional[float]  # last centroid Y (normalized 0–1)
    crossed_line:  bool = False
    direction:     Optional[str] = None   # "entry" or "exit"
    zone:          str = "unknown"
    is_staff:      bool = False
    frame_count:   int = 0
    positions:     List[Tuple[float, float]] = field(default_factory=list)
    signature:     Optional[List[float]] = None
    best_crop_area: float = 0.0
    # Demographics (None = not detected)
    gender_pred:   Optional[str] = None
    age_pred:      Optional[int] = None
    age_bucket:    Optional[str] = None
    is_face_hidden: bool = False
    # Grouping (None = solo; set by external group-detection logic)
    group_id:      Optional[str] = None
    group_size:    Optional[int] = None
    # Active zone dwell tracking
    zone_states:   Dict[str, ZoneState] = field(default_factory=dict)
    # Billing-queue tracking
    queue_join_ts: Optional[float] = None
    queue_position: int = 0


class CameraTracker:
    """
    Processes one video file end-to-end.
    Emits structured events in the official Purplle schema.
    """

    def __init__(
        self,
        camera_id:   str,
        video_path:  str,
        events_file: Path,
        store_id:    str = None,
        store_code:  str = None,
        zone_config: Optional[List[dict]] = None,
        id_counter_start: int = 0,
    ):
        self.camera_id   = camera_id
        self.video_path  = video_path
        self.events_file = events_file
        self.line_y_frac = ENTRY_LINE_Y_FRACTION.get(camera_id, 0.5)

        # Store identifiers
        self.store_id    = store_id   or STORE_ID
        self.store_code  = store_code or STORE_CODE

        # Zone config: per-camera zone list from config, or fallback to None
        if zone_config is not None:
            self.zones = zone_config
        else:
            # Try Store 1 config, then Store 2
            all_zones = {**ZONE_CONFIG, **STORE2_ZONE_CONFIG}
            self.zones = all_zones.get(camera_id, [])

        # Whether this is a billing camera (enables queue event emission)
        self.is_billing_cam = any(
            z.get("zone_type") == "BILLING" for z in self.zones
        )

        self.model = YOLO(YOLO_MODEL)
        self.tracks:        Dict[int, TrackState] = {}
        self.exited_tracks: Dict[int, float] = {}
        self.events:        List[dict] = []

        # Person-ID counter (shared across cameras via id_counter_start)
        self._id_counter = id_counter_start

        # Counters
        self.entry_count = 0
        self.exit_count  = 0
        self.staff_ids   = set()

        # Queue state for billing cameras
        self._queue_occupants: Dict[int, float] = {}  # track_id → join_ts

        logger.info(f"[{camera_id}] Initialized tracker → {video_path} | zones={len(self.zones)}")

    # ── Token generation ────────────────────────────────────────────────────

    def _next_id_token(self) -> str:
        self._id_counter += 1
        return f"ID_{self._id_counter:05d}"

    # ── Main processing loop ────────────────────────────────────────────────

    def process(self):
        cap = cv2.VideoCapture(self.video_path)
        if not cap.isOpened():
            logger.error(f"[{self.camera_id}] Cannot open video: {self.video_path}")
            return

        fps    = cap.get(cv2.CAP_PROP_FPS) or 25.0
        total  = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width  = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        line_y = int(height * self.line_y_frac)

        logger.info(f"[{self.camera_id}] {width}x{height} @ {fps:.1f}fps, {total} frames")

        frame_num   = 0
        results_gen = self.model.track(
            source=self.video_path,
            stream=True,
            conf=CONFIDENCE_THRESH,
            iou=IOU_THRESH,
            classes=CLASSES,
            tracker=TRACKER_CONFIG,
            device=DEVICE,
            verbose=False,
        )

        for result in results_gen:
            frame_num += 1
            timestamp = frame_num / fps

            if result.boxes is None or result.boxes.id is None:
                continue

            boxes     = result.boxes.xyxy.cpu().numpy()
            track_ids = result.boxes.id.cpu().numpy().astype(int)
            confs     = result.boxes.conf.cpu().numpy()
            frame     = getattr(result, "orig_img", None)

            active_ids = set()

            for box, tid, conf in zip(boxes, track_ids, confs):
                x1, y1, x2, y2 = box
                cx  = (x1 + x2) / 2 / width
                cy  = (y1 + y2) / 2 / height
                cx_abs = (x1 + x2) / 2
                cy_abs = (y1 + y2) / 2

                active_ids.add(tid)

                # ── Initialise new track ────────────────────────────────
                if tid not in self.tracks:
                    token = self._next_id_token()
                    gender, age, bucket, face_hidden = _infer_demographics(
                        frame, x1, y1, x2, y2
                    )
                    self.tracks[tid] = TrackState(
                        track_id      = tid,
                        camera        = self.camera_id,
                        id_token      = token,
                        first_seen    = timestamp,
                        last_seen     = timestamp,
                        last_y        = cy,
                        zone          = self._get_zone_name(cx, cy),
                        gender_pred   = gender,
                        age_pred      = age,
                        age_bucket    = bucket,
                        is_face_hidden= face_hidden,
                    )
                else:
                    state = self.tracks[tid]
                    prev_y = state.last_y

                    # ── Line-crossing: entry / exit events ─────────────
                    if prev_y is not None and not state.crossed_line:
                        prev_abs = prev_y * height
                        # Downward (top → bottom) = ENTRY
                        if prev_abs < line_y <= cy_abs:
                            if not self._is_reentry(tid, timestamp):
                                state.crossed_line = True
                                state.direction    = "entry"
                                self.entry_count  += 1
                                self._emit_entry_event(state, timestamp, cx, cy)
                                logger.debug(
                                    f"[{self.camera_id}] ENTRY {state.id_token} "
                                    f"t={timestamp:.1f}s total={self.entry_count}"
                                )
                        # Upward (bottom → top) = EXIT
                        elif prev_abs > line_y >= cy_abs:
                            state.crossed_line = True
                            state.direction    = "exit"
                            self.exit_count   += 1
                            self.exited_tracks[tid] = timestamp
                            self._emit_exit_event(state, timestamp, cx, cy)
                            logger.debug(
                                f"[{self.camera_id}] EXIT  {state.id_token} "
                                f"t={timestamp:.1f}s total={self.exit_count}"
                            )

                    # Update state
                    state.last_seen  = timestamp
                    state.last_y     = cy
                    state.frame_count += 1
                    state.positions.append((cx, cy))

                    # ── Zone transition detection ───────────────────────
                    self._update_zone_state(state, tid, cx, cy, cx_abs, cy_abs,
                                            timestamp, width, height)

                # ── Appearance signature (best crop per track) ──────────
                box_area = float(max(0.0, (x2-x1)) * max(0.0, (y2-y1)))
                if frame is not None and box_area > 0:
                    st_sig = self.tracks[tid]
                    if box_area > st_sig.best_crop_area:
                        sig = self._appearance_signature(frame, x1, y1, x2, y2)
                        if sig is not None:
                            st_sig.signature = sig
                            st_sig.best_crop_area = box_area
                            # Refresh demographics on best crop
                            g, a, b, fh = _infer_demographics(frame, x1, y1, x2, y2)
                            if g is not None:
                                st_sig.gender_pred    = g
                                st_sig.age_pred       = a
                                st_sig.age_bucket     = b
                                st_sig.is_face_hidden = fh

            # ── Billing queue state management ──────────────────────────
            if self.is_billing_cam:
                self._update_queue(active_ids, timestamp)

            # ── Staff / loitering check ─────────────────────────────────
            for tid, state in self.tracks.items():
                dwell = timestamp - state.first_seen
                if dwell > STAFF_DWELL_THRESHOLD_SEC and tid not in self.staff_ids:
                    self.staff_ids.add(tid)
                    state.is_staff = True
                    pos = state.positions[-1] if state.positions else (0.5, 0.5)
                    self._emit_event("staff_detected", tid, timestamp,
                                     pos[0], pos[1])

            # ── Real-time flush ─────────────────────────────────────────
            if frame_num % 100 == 0 and self.events:
                self._flush_events()
                self.events.clear()

        cap.release()

        # ── Close any open zone-dwell entries ──────────────────────────
        duration = frame_num / fps
        for tid, state in self.tracks.items():
            for zone_id, zs in list(state.zone_states.items()):
                self._emit_zone_exited(state, zone_id, zs, duration)
            state.zone_states.clear()

        # ── Finalize queue abandons ─────────────────────────────────────
        if self.is_billing_cam:
            for tid, join_ts in list(self._queue_occupants.items()):
                if tid in self.tracks:
                    self._emit_queue_event(
                        self.tracks[tid], join_ts, None, duration, abandoned=True
                    )

        # ── Camera-processed summary event ──────────────────────────────
        self._emit_event("camera_processed", -1, duration, 0, 0, extra={
            "total_entries": self.entry_count,
            "total_exits":   self.exit_count,
            "staff_count":   len(self.staff_ids),
            "duration_sec":  duration,
        })
        self._flush_events()
        logger.info(
            f"[{self.camera_id}] Done. "
            f"entries={self.entry_count} exits={self.exit_count} "
            f"staff={len(self.staff_ids)}"
        )

    # ── Zone helpers ────────────────────────────────────────────────────────

    def _get_zone_for_position(self, cx: float, cy: float) -> Optional[dict]:
        """Return first matching zone definition for normalized (cx, cy)."""
        for zone in self.zones:
            xr = zone.get("x_range", (0.0, 1.0))
            yr = zone.get("y_range", (0.0, 1.0))
            if xr[0] <= cx < xr[1] and yr[0] <= cy < yr[1]:
                return zone
        return None

    def _get_zone_name(self, cx: float, cy: float) -> str:
        """Legacy 3-zone name for backward compat with metrics engine."""
        if cy < 0.33:
            return "entrance_zone"
        elif cy < 0.66:
            return "mid_floor"
        else:
            return "checkout_zone"

    def _update_zone_state(
        self,
        state:    TrackState,
        tid:      int,
        cx:       float,
        cy:       float,
        cx_abs:   float,
        cy_abs:   float,
        timestamp: float,
        width:    int,
        height:   int,
    ):
        """Detect zone entries/exits and emit events accordingly."""
        zone_def = self._get_zone_for_position(cx, cy)

        if zone_def is None:
            # Left all zones — close any open ones
            for zone_id, zs in list(state.zone_states.items()):
                self._emit_zone_exited(state, zone_id, zs, timestamp)
            state.zone_states.clear()
            # Also update legacy zone name
            state.zone = self._get_zone_name(cx, cy)
            return

        zone_id = zone_def["zone_id"]
        state.zone = self._get_zone_name(cx, cy)   # keep legacy name in sync

        # Exit any other active zones
        for old_id in list(state.zone_states.keys()):
            if old_id != zone_id:
                self._emit_zone_exited(state, old_id, state.zone_states[old_id], timestamp)
                del state.zone_states[old_id]

        # Enter this zone if not already in it
        if zone_id not in state.zone_states:
            zs = ZoneState(
                zone_id         = zone_id,
                zone_name       = zone_def["zone_name"],
                zone_type       = zone_def["zone_type"],
                is_revenue_zone = zone_def.get("is_revenue_zone", "No"),
                enter_ts        = timestamp,
                hotspot_x       = round(cx_abs, 1),
                hotspot_y       = round(cy_abs, 1),
            )
            state.zone_states[zone_id] = zs
            self._emit_zone_entered(state, zone_def, zs, timestamp, cx_abs, cy_abs)
        else:
            # Update hotspot
            state.zone_states[zone_id].hotspot_x = round(cx_abs, 1)
            state.zone_states[zone_id].hotspot_y = round(cy_abs, 1)

    # ── Queue management (billing cameras) ─────────────────────────────────

    def _update_queue(self, active_ids: set, timestamp: float):
        """Track queue join/leave in billing zone."""
        # Find billing zone definition
        billing_zone = next(
            (z for z in self.zones if z.get("zone_type") == "BILLING"), None
        )
        if billing_zone is None:
            return

        # Determine which active tracks are in the billing zone
        in_billing = set()
        for tid in active_ids:
            if tid not in self.tracks:
                continue
            st = self.tracks[tid]
            if st.is_staff:
                continue
            pos = st.positions[-1] if st.positions else (0.5, 0.5)
            zd = self._get_zone_for_position(pos[0], pos[1])
            if zd and zd.get("zone_type") == "BILLING":
                in_billing.add(tid)

        # New arrivals to billing queue
        for tid in in_billing - set(self._queue_occupants.keys()):
            self._queue_occupants[tid] = timestamp
            if tid in self.tracks:
                self.tracks[tid].queue_position = len(self._queue_occupants)

        # Departures from billing queue
        for tid in list(self._queue_occupants.keys()):
            if tid not in in_billing:
                join_ts = self._queue_occupants.pop(tid)
                wait    = timestamp - join_ts
                served  = wait < 120   # >2 min = probable abandon
                if tid in self.tracks:
                    self._emit_queue_event(
                        self.tracks[tid], join_ts, timestamp, timestamp,
                        abandoned=not served
                    )

    def _emit_queue_event(
        self,
        state:     TrackState,
        join_ts:   float,
        served_ts: Optional[float],
        exit_ts:   float,
        abandoned: bool,
    ):
        wait_sec  = round(exit_ts - join_ts)
        billing_z = next(
            (z for z in self.zones if z.get("zone_type") == "BILLING"),
            {"zone_id": "UNKNOWN", "zone_name": "Billing", "zone_type": "BILLING",
             "is_revenue_zone": "Yes"}
        )
        event = {
            "queue_event_id":       str(uuid.uuid4()),
            "event_type":           "queue_abandoned" if abandoned else "queue_completed",
            "track_id":             int(state.track_id),
            "id_token":             state.id_token,
            "store_id":             self.store_id,
            "camera_id":            self.camera_id,
            "zone_id":              billing_z["zone_id"],
            "zone_name":            billing_z["zone_name"],
            "zone_type":            billing_z["zone_type"],
            "is_revenue_zone":      billing_z.get("is_revenue_zone", "Yes"),
            "queue_join_ts":        _ts(join_ts),
            "queue_served_ts":      _ts(served_ts) if (served_ts and not abandoned) else None,
            "queue_exit_ts":        _ts(exit_ts),
            "wait_seconds":         wait_sec,
            "queue_position_at_join": state.queue_position,
            "abandoned":            abandoned,
            "zone_hotspot_x":       round(state.positions[-1][0] * 1920, 1) if state.positions else 0,
            "zone_hotspot_y":       round(state.positions[-1][1] * 1080, 1) if state.positions else 0,
            "gender":               state.gender_pred,
            "age":                  state.age_pred,
            "age_bucket":           state.age_bucket,
            "wall_time":            _wall_time(),
        }
        self.events.append(event)

    # ── Zone event emitters ─────────────────────────────────────────────────

    def _emit_zone_entered(
        self,
        state:    TrackState,
        zone_def: dict,
        zs:       ZoneState,
        timestamp: float,
        cx_abs:   float,
        cy_abs:   float,
    ):
        event = {
            "event_type":       "zone_entered",
            "track_id":         int(state.track_id),
            "id_token":         state.id_token,
            "store_id":         self.store_id,
            "camera_id":        self.camera_id,
            "zone_id":          zone_def["zone_id"],
            "zone_name":        zone_def["zone_name"],
            "zone_type":        zone_def["zone_type"],
            "is_revenue_zone":  zone_def.get("is_revenue_zone", "No"),
            "event_time":       _ts(timestamp),
            "timestamp_s":      round(timestamp, 3),
            "zone_hotspot_x":   round(cx_abs, 1),
            "zone_hotspot_y":   round(cy_abs, 1),
            "gender":           state.gender_pred,
            "age":              state.age_pred,
            "age_bucket":       state.age_bucket,
            "is_staff":         state.is_staff,
            # Legacy compat fields
            "camera_id_legacy": self.camera_id,
            "zone":             state.zone,
            "wall_time":        _wall_time(),
        }
        self.events.append(event)

    def _emit_zone_exited(
        self,
        state:     TrackState,
        zone_id:   str,
        zs:        ZoneState,
        timestamp: float,
    ):
        dwell_sec = round(timestamp - zs.enter_ts, 1)
        event = {
            "event_type":       "zone_exited",
            "track_id":         int(state.track_id),
            "id_token":         state.id_token,
            "store_id":         self.store_id,
            "camera_id":        self.camera_id,
            "zone_id":          zone_id,
            "zone_name":        zs.zone_name,
            "zone_type":        zs.zone_type,
            "is_revenue_zone":  zs.is_revenue_zone,
            "event_time":       _ts(timestamp),
            "timestamp_s":      round(timestamp, 3),
            "zone_hotspot_x":   zs.hotspot_x,
            "zone_hotspot_y":   zs.hotspot_y,
            "dwell_seconds":    dwell_sec,
            "gender":           state.gender_pred,
            "age":              state.age_pred,
            "age_bucket":       state.age_bucket,
            "is_staff":         state.is_staff,
            # Legacy compat
            "zone":             state.zone,
            "wall_time":        _wall_time(),
        }
        self.events.append(event)

    # ── Entry / Exit event emitters ─────────────────────────────────────────

    def _emit_entry_event(self, state: TrackState, timestamp: float,
                           cx: float, cy: float):
        event = {
            "event_type":       "entry",
            "id_token":         state.id_token,
            "store_code":       self.store_code,
            "store_id":         self.store_id,
            "camera_id":        self.camera_id,
            "event_timestamp":  _ts(timestamp),
            "timestamp_s":      round(timestamp, 3),
            "track_id":         int(state.track_id),
            "is_staff":         state.is_staff,
            "gender_pred":      state.gender_pred,
            "age_pred":         state.age_pred,
            "age_bucket":       state.age_bucket,
            "is_face_hidden":   state.is_face_hidden,
            "group_id":         state.group_id,
            "group_size":       state.group_size,
            "position":         {"x": round(cx, 4), "y": round(cy, 4)},
            "zone":             state.zone,
            "wall_time":        _wall_time(),
            # Legacy compat
            "event_type_legacy": "person_entered",
        }
        self.events.append(event)

    def _emit_exit_event(self, state: TrackState, timestamp: float,
                          cx: float, cy: float):
        dwell = round(timestamp - state.first_seen, 1)
        event = {
            "event_type":       "exit",
            "id_token":         state.id_token,
            "store_code":       self.store_code,
            "store_id":         self.store_id,
            "camera_id":        self.camera_id,
            "event_timestamp":  _ts(timestamp),
            "timestamp_s":      round(timestamp, 3),
            "track_id":         int(state.track_id),
            "is_staff":         state.is_staff,
            "gender_pred":      state.gender_pred,
            "age_pred":         state.age_pred,
            "age_bucket":       state.age_bucket,
            "is_face_hidden":   state.is_face_hidden,
            "group_id":         state.group_id,
            "group_size":       state.group_size,
            "dwell_seconds":    dwell,
            "position":         {"x": round(cx, 4), "y": round(cy, 4)},
            "zone":             state.zone,
            "wall_time":        _wall_time(),
            "event_type_legacy": "person_exited",
        }
        self.events.append(event)

    # ── Generic event emitter (legacy compat) ───────────────────────────────

    def _emit_event(
        self,
        event_type: str,
        track_id:   int,
        timestamp:  float,
        cx:         float,
        cy:         float,
        extra:      dict = None,
    ):
        """Generic event for staff_detected and camera_processed."""
        event = {
            "event_type":  event_type,
            "camera_id":   self.camera_id,
            "store_id":    self.store_id,
            "track_id":    int(track_id),
            "timestamp_s": float(round(timestamp, 3)),
            "position":    {"x": float(round(cx, 4)), "y": float(round(cy, 4))},
            "zone":        self._get_zone_name(float(cx), float(cy)),
            "wall_time":   _wall_time(),
        }
        if extra:
            cleaned = {}
            for k, v in extra.items():
                cleaned[k] = v.item() if hasattr(v, "item") else v
            event.update(cleaned)
        self.events.append(event)

    # ── Appearance signature ────────────────────────────────────────────────

    def _appearance_signature(self, frame, x1, y1, x2, y2) -> Optional[List[float]]:
        """HSV histogram embedding for cross-camera ReID."""
        try:
            h, w = frame.shape[:2]
            xa, ya = max(0, int(x1)), max(0, int(y1))
            xb, yb = min(w, int(x2)), min(h, int(y2))
            if xb - xa < 4 or yb - ya < 4:
                return None
            crop = frame[ya:yb, xa:xb]
            hsv  = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 4],
                                [0, 180, 0, 256, 0, 256])
            hist = hist.flatten().astype("float32")
            s = hist.sum()
            if s <= 0:
                return None
            hist /= s
            return hist.tolist()
        except Exception:
            return None

    def get_track_signatures(self) -> List[dict]:
        """Per-track appearance signatures for cross-camera ReID."""
        return [
            {
                "camera":     self.camera_id,
                "track_id":   int(tid),
                "id_token":   st.id_token,
                "first_seen": float(st.first_seen),
                "signature":  st.signature,
            }
            for tid, st in self.tracks.items()
            if not st.is_staff
        ]

    # ── Re-entry dedup ──────────────────────────────────────────────────────

    def _is_reentry(self, track_id: int, timestamp: float) -> bool:
        if track_id in self.exited_tracks:
            return (timestamp - self.exited_tracks[track_id]) < RE_ENTRY_COOLDOWN
        return False

    # ── Event flusher ───────────────────────────────────────────────────────

    def _flush_events(self):
        import numpy as np

        def _conv(obj):
            if isinstance(obj, np.integer):  return int(obj)
            if isinstance(obj, np.floating): return float(obj)
            if isinstance(obj, np.ndarray):  return obj.tolist()
            raise TypeError(f"Not JSON serializable: {type(obj).__name__}")

        self.events_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.events_file, "a", encoding="utf-8") as f:
            for ev in self.events:
                f.write(json.dumps(ev, default=_conv, ensure_ascii=False) + "\n")
        logger.info(
            f"[{self.camera_id}] Flushed {len(self.events)} events → {self.events_file}"
        )


# ── Utility functions ───────────────────────────────────────────────────────

def _ts(video_seconds: Optional[float]) -> Optional[str]:
    """Convert video-relative seconds to a pseudo-ISO timestamp string.
    In production this would be anchored to a real recording start time.
    Here we use a fixed epoch offset for demonstration purposes."""
    if video_seconds is None:
        return None
    import datetime
    # Anchor: 2026-03-08 18:10:00 UTC (matches the sample events file)
    base = datetime.datetime(2026, 3, 8, 18, 10, 0)
    dt   = base + datetime.timedelta(seconds=video_seconds)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f")


def _wall_time() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())