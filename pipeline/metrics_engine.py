"""
pipeline/metrics_engine.py
Converts raw events + sales CSV into business metrics.
"""

import json
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional
from loguru import logger
from collections import defaultdict, Counter

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    EVENTS_FILE, SALES_CSV, STORE_DATE,
    CROWD_SURGE_THRESHOLD, LOITERING_THRESHOLD_SEC,
    STAFF_DWELL_THRESHOLD_SEC, QUEUE_THRESHOLD,
    QUEUE_WINDOW_SEC, BOUNCE_THRESHOLD_SEC, STORE_CAPACITY,
    CAMERA_CONFIG,
)

# Column aliases — new POS schema uses 'total_amount' (was 'GMV'/'NMV').
# We treat total_amount as net revenue (NMV equivalent).
_REVENUE_COL = "total_amount"


def load_global_ids() -> dict:
    """Load the cross-camera ReID mapping/summary if the pipeline produced it."""
    gid_file = EVENTS_FILE.parent / "global_ids.json"
    if not gid_file.exists():
        return {}
    try:
        with open(gid_file) as f:
            return json.load(f)
    except Exception:
        return {}


from functools import lru_cache


@lru_cache(maxsize=1)
def get_reid_summary() -> dict:
    """
    Cross-camera ReID summary for the dashboard/API.

    Cached: a single /metrics request fans out to footfall, conversion,
    funnel, checkout and ai_context, all of which call this. Without the
    cache global_ids.json would be re-read from disk 5+ times per request.
    Call get_reid_summary.cache_clear() after re-running the pipeline.
    """
    data = load_global_ids()
    summary = data.get("summary", {}) if data else {}
    return {
        "unique_people": summary.get("unique_people", 0),
        "total_local_tracks": summary.get("total_local_tracks", 0),
        "cross_camera": summary.get("cross_camera", []),
        "available": bool(data),
    }


def load_events() -> List[dict]:
    if not EVENTS_FILE.exists():
        logger.warning("Events file not found — returning empty list")
        return []
    events = []
    with open(EVENTS_FILE) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return events


def load_sales() -> pd.DataFrame:
    """
    Load POS sales CSV.
    Supports both the new simplified 7-column schema
    (order_id, order_date, order_time, store_id, product_id, brand_name, total_amount)
    and the legacy 38-column schema (Brigade_Bangalore CSV).
    """
    if not SALES_CSV.exists():
        logger.warning(f"Sales CSV not found: {SALES_CSV}")
        return pd.DataFrame()
    df = pd.read_csv(SALES_CSV)
    df["order_time"] = pd.to_datetime(df["order_time"], format="%H:%M:%S", errors="coerce")
    # Normalise revenue column: legacy CSV uses 'GMV', new CSV uses 'total_amount'
    if "total_amount" not in df.columns and "GMV" in df.columns:
        df["total_amount"] = df["GMV"]
    return df


# Cameras designated as the genuine store entry point. Footfall is counted
# ONLY from these to avoid double-counting people who also pass an exit cam.
ENTRY_CAMERAS = {
    cam for cam, cfg in CAMERA_CONFIG.items()
    if cfg.get("role") == "entrance"
} or {"CAM_1"}


def get_footfall_metrics(events: List[dict]) -> dict:
    # Accept both official schema ('entry') and legacy ('person_entered')
    entry_events = [e for e in events if e["event_type"] in ("person_entered", "entry")]
    # Staff are flagged only after STAFF_DWELL_THRESHOLD_SEC (10 min). Short
    # demo clips never trigger this, so staff_ids is empty on the sample data;
    # the filter still applies correctly on full-length footage.
    staff_ids = {
        (e["camera_id"], e["track_id"])
        for e in events if e["event_type"] == "staff_detected"
    }
    # Count footfall only at the designated entry camera(s) so that a single
    # shopper crossing multiple cameras is not counted several times.
    customer_entries = [
        e for e in entry_events
        if e["camera_id"] in ENTRY_CAMERAS
        and (e["camera_id"], e["track_id"]) not in staff_ids
    ]
    peak_hour = None
    if customer_entries:
        hours = [int(e["timestamp_s"] // 3600) % 24 for e in customer_entries]
        peak_hour = Counter(hours).most_common(1)[0][0]

    # If cross-camera ReID resolved global_ids, prefer the de-duplicated
    # unique-people count as the true footfall figure.
    reid = get_reid_summary()
    unique_global = reid["unique_people"] if reid.get("available") else None

    return {
        "total_footfall": unique_global if unique_global is not None else len(customer_entries),
        "footfall_entry_camera": len(customer_entries),
        "unique_visitors_global": unique_global,
        "reid_available": reid.get("available", False),
        "cross_camera_matches": len(reid.get("cross_camera", [])),
        "total_entries":  len(entry_events),
        "staff_excluded": len(staff_ids),
        "peak_hour":      peak_hour,
        "by_camera": {
            cam: len([e for e in customer_entries if e["camera_id"] == cam])
            for cam in set(e["camera_id"] for e in customer_entries)
        }
    }


def get_conversion_metrics(events: List[dict], sales: pd.DataFrame) -> dict:
    footfall = get_footfall_metrics(events)
    total_visitors = footfall["total_footfall"]
    if sales.empty:
        return {"conversion_rate_pct": None, "total_visitors": total_visitors,
                "total_buyers": 0, "note": "Sales data not available"}

    # New POS schema: buyer count = unique order_ids (no customer_number column).
    # Legacy schema: unique non-guest customer_numbers.
    if "customer_number" in sales.columns:
        real_buyers = sales[sales["customer_number"] != 1000000000]["customer_number"].nunique()
    else:
        real_buyers = sales["order_id"].nunique()

    total_orders   = sales["order_id"].nunique()
    total_revenue  = round(float(sales[_REVENUE_COL].sum()), 2)
    avg_basket     = round(total_revenue / total_orders, 2) if total_orders else 0

    # Raw rate: buyers (full sales day) / visitors (short CCTV window).
    # This is NOT directly comparable and is kept only for transparency.
    raw_conversion = round((real_buyers / total_visitors * 100), 2) if total_visitors > 0 else 0.0

    # Honest comparability layer: the CCTV clips and the sales CSV cover very
    # different time spans. We surface the mismatch explicitly and provide a
    # clearly-labelled NORMALIZED estimate.
    prov = get_data_provenance(events, sales)
    cctv_min  = prov["cctv_window_min"]
    sales_min = prov["sales_window_min"]
    estimate = None
    if cctv_min and sales_min and total_visitors > 0:
        projected_visitors = total_visitors * (sales_min / cctv_min)
        if projected_visitors > 0:
            estimate = round((real_buyers / projected_visitors * 100), 2)

    return {
        "conversion_rate_pct":          raw_conversion,
        "conversion_rate_estimate_pct": estimate,
        "total_visitors":      total_visitors,
        "total_buyers":        real_buyers,
        "total_orders":        total_orders,
        "total_gmv":           total_revenue,   # key kept for API compat; value = total_amount
        "avg_basket_value":    avg_basket,
        "comparability": {
            "status": "not_directly_comparable",
            "reason": (
                "Footfall is measured from short CCTV sample clips "
                f"(~{cctv_min} min) while sales cover the full POS window "
                f"(~{sales_min} min). Raw conversion divides full-day buyers "
                "by sample-window visitors and is therefore inflated."
            ),
            "cctv_window_min":  cctv_min,
            "sales_window_min": sales_min,
            "recommended_metric": "conversion_rate_estimate_pct",
        },
    }


def get_funnel(events: List[dict], sales: pd.DataFrame) -> dict:
    footfall = get_footfall_metrics(events)
    entered  = footfall["total_footfall"]
    # Count unique tracks that ever appeared in the checkout zone
    checkout_visits = len(set(
        (e["camera_id"], e["track_id"])
        for e in events if e.get("zone") == "checkout_zone"
    ))
    purchased = 0
    if not sales.empty:
        if "customer_number" in sales.columns:
            purchased = sales[sales["customer_number"] != 1000000000]["customer_number"].nunique()
        else:
            purchased = sales["order_id"].nunique()
    if entered == 0:
        browsed = checkout_visits = purchased = 0
    else:
        browsed         = min(max(checkout_visits, purchased), entered)
        checkout_visits = min(checkout_visits, browsed)
        purchased       = min(purchased, checkout_visits)
    return {
        "stages": [
            {"stage": "Entered store",    "count": entered,        "pct": 100.0 if entered else 0.0},
            {"stage": "Browsed store",    "count": browsed,        "pct": round(browsed / entered * 100, 1) if entered else 0},
            {"stage": "Reached checkout", "count": checkout_visits,"pct": round(checkout_visits / entered * 100, 1) if entered else 0},
            {"stage": "Purchased",        "count": purchased,      "pct": round(purchased / entered * 100, 1) if entered else 0},
        ]
    }


def get_anomalies(events: List[dict]) -> List[dict]:
    anomalies = []
    entry_times = sorted([e["timestamp_s"] for e in events
                          if e["event_type"] in ("person_entered", "entry")])
    WINDOW_SEC = 60
    for t in entry_times:
        window = [x for x in entry_times if t <= x < t + WINDOW_SEC]
        if len(window) >= CROWD_SURGE_THRESHOLD:
            anomalies.append({"type": "crowd_surge", "severity": "high",
                               "timestamp_s": t, "detail": f"{len(window)} people entered within {WINDOW_SEC}s"})
            break
    track_times: Dict = defaultdict(list)
    for e in events:
        if e["event_type"] == "person_detected":
            track_times[(e["camera_id"], e["track_id"])].append(e["timestamp_s"])
    for (cam, tid), times in track_times.items():
        dwell = max(times) - min(times) if times else 0
        if LOITERING_THRESHOLD_SEC < dwell < STAFF_DWELL_THRESHOLD_SEC:
            anomalies.append({"type": "loitering", "severity": "medium", "camera": cam,
                               "track_id": tid, "dwell_sec": round(dwell, 1),
                               "detail": f"Track {tid} on {cam} stationary for {dwell:.0f}s"})
    return anomalies


def get_heatmap(events: List[dict]) -> dict:
    zone_counts = Counter(
        (e.get("store_id", "ST1008"), e["zone_name"]) for e in events
        if e["event_type"] in ("zone_entered", "person_entered", "entry") and e.get("zone_name")
    )
    # Fallback to legacy zones if no detailed zone_name exists
    if sum(zone_counts.values()) == 0:
        zone_counts = Counter(
            (e.get("store_id", "ST1008"), e["zone"]) for e in events
            if e["event_type"] in ("person_detected", "person_entered", "entry") and e.get("zone")
        )
    return {"zones": [{"store_id": s, "zone": z, "count": c} for (s, z), c in zone_counts.most_common()]}


# ── NEW: Occupancy timeline (Peak Graph) ─────────────────────────────────────

def get_occupancy_timeline(events: List[dict]) -> dict:
    """
    Running store occupancy over time.
    +1 on every entry, -1 on every exit → smooth mountain curve.
    """
    movements = []
    for e in events:
        if e["event_type"] in ("person_entered", "entry"):
            movements.append((e["timestamp_s"], +1))
        elif e["event_type"] in ("person_exited", "exit"):
            movements.append((e["timestamp_s"], -1))

    if not movements:
        return {"timeline": [], "peak_occupancy": 0, "peak_time_s": 0, "avg_occupancy": 0}

    movements.sort()
    timeline  = []
    occupancy = 0
    for ts, delta in movements:
        occupancy = max(0, occupancy + delta)
        timeline.append({"t": round(ts, 1), "occupancy": occupancy})

    # Add t=0 baseline
    timeline = [{"t": 0.0, "occupancy": 0}] + timeline

    peak = max(timeline, key=lambda x: x["occupancy"])
    avg  = round(sum(p["occupancy"] for p in timeline) / len(timeline), 1)

    return {
        "timeline":       timeline,
        "peak_occupancy": peak["occupancy"],
        "peak_time_s":    peak["t"],
        "avg_occupancy":  avg,
    }


# ── NEW: Hourly sales timeline ────────────────────────────────────────────────

def get_sales_timeline(sales: pd.DataFrame) -> dict:
    """Hourly revenue + orders breakdown from sales CSV."""
    if sales.empty:
        return {"hourly": []}
    s = sales.copy()
    s["hour"] = s["order_time"].dt.hour
    agg_dict = {"gmv": (_REVENUE_COL, "sum"), "orders": ("order_id", "nunique")}
    if "customer_number" in s.columns:
        agg_dict["customers"] = ("customer_number", "nunique")
    hourly = s.groupby("hour").agg(**agg_dict).reset_index()
    result = []
    for _, r in hourly.iterrows():
        row = {
            "hour":   f"{int(r['hour']):02d}:00",
            "gmv":    round(float(r["gmv"]), 2),
            "orders": int(r["orders"]),
        }
        if "customers" in r.index:
            row["customers"] = int(r["customers"])
        result.append(row)
    return {"hourly": result}


# ── NEW: Dwell time distribution ─────────────────────────────────────────────

def get_dwell_distribution(events: List[dict]) -> dict:
    """Distribution of time spent in store per track."""
    track_times: Dict = defaultdict(list)
    for e in events:
        if "track_id" in e and "timestamp_s" in e:
            track_times[(e["camera_id"], e["track_id"])].append(e["timestamp_s"])

    buckets = {"<1 min": 0, "1-3 min": 0, "3-5 min": 0, ">5 min": 0}
    for times in track_times.values():
        dwell = max(times) - min(times) if len(times) > 1 else 0
        if dwell < 60:       buckets["<1 min"]  += 1
        elif dwell < 180:    buckets["1-3 min"] += 1
        elif dwell < 300:    buckets["3-5 min"] += 1
        else:                buckets[">5 min"]  += 1

    return {"buckets": [{"range": k, "count": v} for k, v in buckets.items()]}


# ── NEW: Bounce rate ──────────────────────────────────────────────────────────

def get_bounce_rate(events: List[dict]) -> dict:
    """Percentage of visitors who stay less than BOUNCE_THRESHOLD_SEC."""
    track_times: Dict = defaultdict(list)
    for e in events:
        if "track_id" in e and "timestamp_s" in e:
            track_times[(e["camera_id"], e["track_id"])].append(e["timestamp_s"])

    total = len(track_times)
    if total == 0:
        return {"bounce_rate_pct": 0, "bounced": 0, "total_visitors": 0}

    bounced = sum(
        1 for times in track_times.values()
        if (max(times) - min(times) if len(times) > 1 else 0) < BOUNCE_THRESHOLD_SEC
    )
    return {
        "bounce_rate_pct": round(bounced / total * 100, 1),
        "bounced": bounced,
        "total_visitors": total,
    }


# ── NEW: Revenue per visitor ──────────────────────────────────────────────────

def get_revenue_per_visitor(events: List[dict], sales: pd.DataFrame) -> dict:
    """Revenue (total_amount) divided by footfall — key unit economics metric."""
    footfall = get_footfall_metrics(events)["total_footfall"]
    if sales.empty or footfall == 0:
        return {"revenue_per_visitor": 0, "total_gmv": 0, "footfall": footfall}
    total_revenue = float(sales[_REVENUE_COL].sum())
    return {
        "revenue_per_visitor": round(total_revenue / footfall, 2),
        "total_gmv":           round(total_revenue, 2),   # key kept for API compat
        "footfall":            footfall,
    }


# ── NEW: Checkout efficiency ──────────────────────────────────────────────────

def get_checkout_efficiency(events: List[dict], sales: pd.DataFrame) -> dict:
    """Of people who reached checkout zone, how many actually bought?"""
    checkout_visitors = len(set(
        (e["camera_id"], e["track_id"])
        for e in events if e.get("zone") == "checkout_zone"
    ))
    buyers = 0
    if not sales.empty:
        if "customer_number" in sales.columns:
            buyers = sales[sales["customer_number"] != 1000000000]["customer_number"].nunique()
        else:
            buyers = sales["order_id"].nunique()
    efficiency = round(buyers / checkout_visitors * 100, 1) if checkout_visitors > 0 else 0
    return {
        "checkout_efficiency_pct": efficiency,
        "checkout_visitors":       checkout_visitors,
        "buyers":                  buyers,
    }


# ── NEW: Customer journey (zone transitions) ─────────────────────────────────

def get_customer_journey(events: List[dict]) -> dict:
    """
    Track zone-to-zone transitions per person to build a flow diagram.
    Returns transition counts for Sankey visualization.
    """
    # Build zone timeline per track
    track_zones: Dict = defaultdict(list)
    for e in events:
        if e["event_type"] in ("person_detected", "zone_entered") and e.get("zone"):
            track_zones[(e["camera_id"], e["track_id"])].append(
                (e["timestamp_s"], e["zone"])
            )

    # Count transitions
    transitions = Counter()
    for key, zone_list in track_zones.items():
        zone_list.sort(key=lambda x: x[0])
        prev_zone = None
        for _, zone in zone_list:
            if prev_zone and prev_zone != zone:
                transitions[(prev_zone, zone)] += 1
            prev_zone = zone

    # Format for Sankey
    links = [
        {"source": src, "target": tgt, "value": count}
        for (src, tgt), count in transitions.most_common()
    ]

    # Zone visit counts
    zone_visits = Counter()
    for zones in track_zones.values():
        visited = set(z for _, z in zones)
        for z in visited:
            zone_visits[z] += 1

    return {
        "transitions": links,
        "zone_visits": [
            {"zone": z, "unique_visitors": c} for z, c in zone_visits.most_common()
        ],
        "total_tracked": len(track_zones),
    }


# ── NEW: Queue detection ──────────────────────────────────────────────────────

def get_queue_detection(events: List[dict]) -> List[dict]:
    """Detect queue formation in checkout zone."""
    # Accept both official queue events and legacy detection
    checkout_events = [
        e for e in events
        if e.get("zone") == "checkout_zone"
        and e["event_type"] in ("person_detected", "zone_entered", "entry")
    ]
    # Also count completed/abandoned queue events from the new schema
    official_queue = [
        e for e in events
        if e["event_type"] in ("queue_completed", "queue_abandoned")
    ]
    if official_queue:
        return [
            {
                "type":               e["event_type"],
                "timestamp_s":        e.get("timestamp_s", 0),
                "queue_length":       e.get("queue_position_at_join", 1),
                "estimated_wait_min": round(e.get("wait_seconds", 0) / 60, 1),
                "camera":             e.get("camera_id", ""),
                "wait_seconds":       e.get("wait_seconds", 0),
                "abandoned":          e.get("abandoned", False),
                "queue_event_id":     e.get("queue_event_id", ""),
                "recommendation":     "Open additional billing counter" if not e.get("abandoned") else "Reduce queue wait time",
            }
            for e in official_queue
        ]
    if not checkout_events:
        return []

    queues = []
    checkout_events.sort(key=lambda e: e["timestamp_s"])

    for event in checkout_events:
        t = event["timestamp_s"]
        window = [
            e for e in checkout_events
            if t <= e["timestamp_s"] < t + QUEUE_WINDOW_SEC
        ]
        unique_tracks = len(set(e["track_id"] for e in window))

        if unique_tracks >= QUEUE_THRESHOLD:
            # Avoid duplicates within same window
            if queues and abs(queues[-1]["timestamp_s"] - t) < QUEUE_WINDOW_SEC:
                continue
            queues.append({
                "type": "queue_detected",
                "timestamp_s": round(t, 1),
                "queue_length": unique_tracks,
                "estimated_wait_min": round(unique_tracks * 2.5, 1),
                "camera": event["camera_id"],
                "recommendation": "Open additional billing counter",
            })

    return queues


# ── NEW: Footfall-Sales correlation ───────────────────────────────────────────

def get_footfall_sales_correlation(events: List[dict], sales: pd.DataFrame) -> dict:
    """Hourly correlation between footfall and sales."""
    # Hourly footfall from events
    entry_events = [e for e in events if e["event_type"] == "person_entered"]
    ff_by_hour = Counter()
    for e in entry_events:
        hour = int(e["timestamp_s"] // 3600)
        ff_by_hour[hour] += 1

    # Hourly sales
    if sales.empty:
        return {"correlation": None, "hourly": [], "note": "No sales data"}

    s = sales.copy()
    s["hour"] = s["order_time"].dt.hour
    sales_by_hour = s.groupby("hour").agg(
        gmv=(_REVENUE_COL, "sum"),
        orders=("order_id", "nunique"),
    ).to_dict("index")

    # Merge
    all_hours = sorted(set(list(ff_by_hour.keys()) + list(sales_by_hour.keys())))
    hourly = []
    for h in all_hours:
        hourly.append({
            "hour": f"{h:02d}:00",
            "footfall": ff_by_hour.get(h, 0),
            "gmv": round(float(sales_by_hour.get(h, {}).get("gmv", 0)), 2),
            "orders": int(sales_by_hour.get(h, {}).get("orders", 0)),
        })

    # Simple correlation coefficient
    if len(hourly) >= 3:
        import numpy as np
        ff_arr = np.array([h["footfall"] for h in hourly], dtype=float)
        gmv_arr = np.array([h["gmv"] for h in hourly], dtype=float)
        if ff_arr.std() > 0 and gmv_arr.std() > 0:
            corr = float(np.corrcoef(ff_arr, gmv_arr)[0, 1])
        else:
            corr = 0.0
    else:
        corr = None

    return {
        "correlation": round(corr, 3) if corr is not None else None,
        "hourly": hourly,
        "insight": (
            "Strong positive correlation — more footfall drives more sales"
            if corr and corr > 0.7
            else "Weak or no correlation — conversion optimization needed"
            if corr is not None
            else "Insufficient data points"
        ),
    }


# ── AI store summary context (upgraded) ───────────────────────────────────────

def get_ai_context(events: List[dict], sales: pd.DataFrame) -> dict:
    """
    Returns a comprehensive structured context dict for AI insight generation.
    All numbers in one place — passed as prompt context to OpenAI API.
    """
    footfall   = get_footfall_metrics(events)
    conversion = get_conversion_metrics(events, sales)
    occupancy  = get_occupancy_timeline(events)
    anomalies  = get_anomalies(events)
    dwell      = get_dwell_distribution(events)
    heatmap    = get_heatmap(events)
    bounce     = get_bounce_rate(events)
    rpv        = get_revenue_per_visitor(events, sales)
    checkout   = get_checkout_efficiency(events, sales)
    journey    = get_customer_journey(events)
    queues     = get_queue_detection(events)
    provenance = get_data_provenance(events, sales)

    return {
        "provenance":         provenance,
        "footfall":           footfall,
        "conversion":         conversion,
        "peak_occupancy":     occupancy["peak_occupancy"],
        "peak_time_s":        occupancy["peak_time_s"],
        "avg_occupancy":      occupancy["avg_occupancy"],
        "anomaly_count":      len(anomalies),
        "anomalies":          anomalies,
        "dwell_distribution": dwell["buckets"],
        "top_zone":           heatmap["zones"][0]["zone"] if heatmap["zones"] else "unknown",
        "bounce_rate":        bounce,
        "revenue_per_visitor": rpv,
        "checkout_efficiency": checkout,
        "queue_events":       queues,
        "journey_summary":    {
            "total_tracked": journey["total_tracked"],
            "top_transitions": journey["transitions"][:5],
        },
        "sales_summary": {
            "total_gmv":      conversion.get("total_gmv", 0),
            "total_orders":   conversion.get("total_orders", 0),
            "avg_basket":     conversion.get("avg_basket_value", 0),
            "total_buyers":   conversion.get("total_buyers", 0),
        }
    }


def get_data_provenance(events: List[dict], sales: pd.DataFrame) -> dict:
    """
    Describe the time scope of each data source so the mismatch between the
    short CCTV sample clips and the full-day sales CSV is explicit and honest.
    """
    # CCTV window: prefer the duration reported by camera_processed events,
    # otherwise fall back to the max event timestamp.
    durations = [
        e.get("duration_sec", 0)
        for e in events if e["event_type"] == "camera_processed"
    ]
    if durations:
        cctv_sec = max(durations)
    else:
        ts = [e["timestamp_s"] for e in events if "timestamp_s" in e]
        cctv_sec = max(ts) if ts else 0
    cctv_min = round(cctv_sec / 60, 1) if cctv_sec else 0

    # Sales window: span between first and last order_time in the CSV.
    sales_min = 0
    sales_start = sales_end = None
    if not sales.empty and "order_time" in sales.columns:
        valid = sales["order_time"].dropna()
        if not valid.empty:
            sales_start = valid.min()
            sales_end   = valid.max()
            sales_min   = round((sales_end - sales_start).total_seconds() / 60, 1)

    return {
        "cctv_window_min":  cctv_min,
        "sales_window_min": sales_min,
        "sales_start":      sales_start.strftime("%H:%M") if sales_start is not None else None,
        "sales_end":        sales_end.strftime("%H:%M") if sales_end is not None else None,
        "cameras":          len(set(e["camera_id"] for e in events if "camera_id" in e)),
        "note": (
            "Vision metrics (footfall, occupancy, dwell, journey) reflect the "
            "CCTV sample window. Sales metrics (GMV, orders, buyers) reflect "
            "the full POS day. Compare scopes with care."
        ),
        "scopes": {
            "vision": "cctv_sample_window",
            "sales":  "pos_full_day",
        },
    }


def get_all_metrics() -> dict:
    """Full snapshot of all metrics — used by /metrics endpoint."""
    events = load_events()
    sales  = load_sales()
    return {
        "provenance":         get_data_provenance(events, sales),
        "footfall":           get_footfall_metrics(events),
        "conversion":         get_conversion_metrics(events, sales),
        "funnel":             get_funnel(events, sales),
        "anomalies":          get_anomalies(events),
        "heatmap":            get_heatmap(events),
        "occupancy":          get_occupancy_timeline(events),
        "sales_timeline":     get_sales_timeline(sales),
        "dwell":              get_dwell_distribution(events),
        "bounce_rate":        get_bounce_rate(events),
        "revenue_per_visitor": get_revenue_per_visitor(events, sales),
        "checkout_efficiency": get_checkout_efficiency(events, sales),
        "journey":            get_customer_journey(events),
        "queue_detection":    get_queue_detection(events),
        "correlation":        get_footfall_sales_correlation(events, sales),
    }