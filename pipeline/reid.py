"""
pipeline/reid.py
Cross-camera re-identification (global_id resolution).

Goal
----
Each camera tracks people independently, so the same shopper crossing
CAM_1 -> CAM_4 gets a different local track_id per camera. This module
stitches those local tracks into a single `global_id` so that footfall
counts UNIQUE people, not per-camera detections.

Approach (hackathon-pragmatic, CPU-only, zero heavy deps)
--------------------------------------------------------
  1. Each local track contributes one appearance signature (an HSV colour
     histogram extracted from its best detection crop in tracker.py).
  2. We maintain a gallery of global identities {global_id: signature}.
  3. For each local track (processed in time order) we find the best gallery
     match by cosine similarity within a time window. Above threshold ->
     reuse that global_id; otherwise mint a new one.

This is honest *appearance-based* matching, not deep ReID. The accuracy
upgrade path is a learned embedding (torchreid OSNet, or BoT-SORT's built-in
ReID head); the gallery-matching logic here stays identical — only the
signature vector changes.
"""

from __future__ import annotations

import numpy as np
from typing import Dict, List, Optional, Tuple
from loguru import logger

# Tunables
REID_SIM_THRESHOLD = 0.72     # cosine similarity to accept a match
REID_TIME_WINDOW_S = 180.0    # only match tracks seen within this window


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity between two 1-D vectors. Returns 0 for degenerate input."""
    if a is None or b is None:
        return 0.0
    a = np.asarray(a, dtype=float).ravel()
    b = np.asarray(b, dtype=float).ravel()
    if a.size == 0 or b.size == 0 or a.shape != b.shape:
        return 0.0
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


class GlobalIDResolver:
    """
    Resolves local per-camera tracks into stable cross-camera global_ids.

    Each gallery entry keeps a running-average signature so a global identity
    seen on several cameras converges to a robust appearance template.
    """

    def __init__(
        self,
        sim_threshold: float = REID_SIM_THRESHOLD,
        time_window_s: float = REID_TIME_WINDOW_S,
    ):
        self.sim_threshold = sim_threshold
        self.time_window_s = time_window_s
        self._next_id = 1
        # global_id -> {"sig": np.ndarray, "count": int, "last_seen": float, "cameras": set}
        self.gallery: Dict[int, dict] = {}

    def _new_global_id(self, sig: np.ndarray, camera: str, t: float) -> int:
        gid = self._next_id
        self._next_id += 1
        self.gallery[gid] = {
            "sig": np.asarray(sig, dtype=float).ravel(),
            "count": 1,
            "last_seen": t,
            "cameras": {camera},
        }
        return gid

    def assign(
        self,
        signature: Optional[List[float]],
        camera: str,
        first_seen: float,
    ) -> int:
        """
        Assign a global_id to one local track given its appearance signature,
        camera, and first_seen time. Mutates the gallery.
        """
        # No usable signature -> always a fresh identity (cannot match safely).
        if signature is None or len(signature) == 0:
            return self._new_global_id(np.zeros(1), camera, first_seen)

        sig = np.asarray(signature, dtype=float).ravel()

        best_gid, best_sim = None, 0.0
        for gid, entry in self.gallery.items():
            # Never merge a new track into an identity already seen on this
            # SAME camera. Local tracking already deduplicates within a camera,
            # so a fresh same-camera track is, by definition, a different
            # person. (Without this guard, two distinct shoppers on one camera
            # could collapse into a single global_id and under-count footfall.)
            if camera in entry["cameras"]:
                continue
            if abs(first_seen - entry["last_seen"]) > self.time_window_s:
                continue
            sim = cosine_similarity(sig, entry["sig"])
            if sim > best_sim:
                best_gid, best_sim = gid, sim

        if best_gid is not None and best_sim >= self.sim_threshold:
            entry = self.gallery[best_gid]
            n = entry["count"]
            # Running average keeps the template stable across appearances.
            entry["sig"] = (entry["sig"] * n + sig) / (n + 1)
            entry["count"] = n + 1
            entry["last_seen"] = max(entry["last_seen"], first_seen)
            entry["cameras"].add(camera)
            return best_gid

        return self._new_global_id(sig, camera, first_seen)

    def cross_camera_identities(self) -> List[dict]:
        """Global identities seen on more than one camera — the demo highlight."""
        out = []
        for gid, entry in self.gallery.items():
            if len(entry["cameras"]) > 1:
                out.append({
                    "global_id": gid,
                    "cameras": sorted(entry["cameras"]),
                    "appearances": entry["count"],
                })
        return sorted(out, key=lambda x: -x["appearances"])

    @property
    def unique_count(self) -> int:
        return len(self.gallery)


def resolve_global_ids(track_signatures: List[dict]) -> Tuple[Dict[Tuple[str, int], int], dict]:
    """
    Resolve a batch of local tracks into global_ids.

    Parameters
    ----------
    track_signatures : list of dicts, each with:
        {"camera": str, "track_id": int, "first_seen": float, "signature": list[float] | None}

    Returns
    -------
    mapping : {(camera, track_id): global_id}
    summary : {"unique_people": int, "cross_camera": [...], "total_local_tracks": int}
    """
    resolver = GlobalIDResolver()
    # Process in chronological order so earlier appearances seed the gallery.
    ordered = sorted(track_signatures, key=lambda s: s.get("first_seen", 0.0))

    mapping: Dict[Tuple[str, int], int] = {}
    for tr in ordered:
        gid = resolver.assign(
            tr.get("signature"),
            tr.get("camera", "unknown"),
            float(tr.get("first_seen", 0.0)),
        )
        mapping[(tr["camera"], int(tr["track_id"]))] = gid

    summary = {
        "unique_people": resolver.unique_count,
        "total_local_tracks": len(track_signatures),
        "cross_camera": resolver.cross_camera_identities(),
    }
    logger.info(
        f"[reid] {len(track_signatures)} local tracks -> {resolver.unique_count} "
        f"unique people ({len(summary['cross_camera'])} seen on multiple cameras)"
    )
    return mapping, summary
