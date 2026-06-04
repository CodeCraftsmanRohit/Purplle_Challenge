"""
config.py — Central configuration for Store Intelligence System
All tunable parameters in one place.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()  # Load .env file (OPENAI_API_KEY, etc.)

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR      = Path(__file__).parent
DATA_DIR      = BASE_DIR / "data"
VIDEO_DIR     = DATA_DIR / "videos"
EVENTS_DIR    = DATA_DIR / "events"
SALES_DIR     = DATA_DIR / "sales"
LAYOUTS_DIR   = DATA_DIR / "layouts"
EVENTS_FILE   = EVENTS_DIR / "events.jsonl"
METRICS_FILE  = EVENTS_DIR / "metrics_cache.json"

# ── Store 1 configuration ───────────────────────────────────────────────────
STORE_ID    = "ST1008"
STORE_CODE  = "store_1008"          # Official Purplle store code
STORE_DATE  = "10-04-2026"
STORE_NAME  = "Brigade Road, Bangalore"
STORE_CITY  = "BLR"                 # Used in zone ID format: PURPLLE_{CITY}_{ID}_{ZONE}
STORE_LAYOUT_PNG = LAYOUTS_DIR / "store1_layout.png"

# Sales CSV — new simplified 7-column schema (order_id, order_date, order_time,
# store_id, product_id, brand_name, total_amount)
SALES_CSV = SALES_DIR / "POS_sample_transactions.csv"

# ── Store 2 configuration ───────────────────────────────────────────────────
STORE2_ID          = "ST1076"
STORE2_CODE        = "store_1076"
STORE2_DATE        = "08-03-2026"
STORE2_NAME        = "Purplle Store 2"
STORE2_CITY        = "MUM"
STORE2_VIDEO_DIR   = VIDEO_DIR / "store2"
STORE2_LAYOUT_PNG  = LAYOUTS_DIR / "store2_layout.png"

# ── Camera config — Store 1 ─────────────────────────────────────────────────
# Map each camera to a logical role in the store
CAMERA_CONFIG = {
    "CAM_1": {"role": "entrance",   "is_entry_cam": True},
    "CAM_2": {"role": "floor_main", "is_entry_cam": False},
    "CAM_3": {"role": "floor_alt",  "is_entry_cam": False},
    "CAM_4": {"role": "checkout",   "is_entry_cam": False},
    "CAM_5": {"role": "exit",       "is_entry_cam": True},
}

# ── Camera config — Store 2 ─────────────────────────────────────────────────
# Files from NewResouces/Store 2/
STORE2_CAMERA_CONFIG = {
    "S2_CAM_ENTRY1":   {"role": "entrance",   "is_entry_cam": True,  "file": "entry 1.mp4"},
    "S2_CAM_ENTRY2":   {"role": "entrance_b", "is_entry_cam": True,  "file": "entry 2.mp4"},
    "S2_CAM_ZONE":     {"role": "floor_main", "is_entry_cam": False, "file": "zone.mp4"},
    "S2_CAM_BILLING":  {"role": "checkout",   "is_entry_cam": False, "file": "billing_area.mp4"},
}

# ── Zone definitions — Store 1 (official Purplle zone_id format) ────────────
# Format: PURPLLE_{CITY}_{STORE_ID}_{ZONE_CODE}
# Zones are defined as vertical-fraction bands of the frame (y_min, y_max)
# and horizontal bands (x_min, x_max). In production these would come from
# the store layout PNG polygon annotations.
ZONE_CONFIG = {
    "CAM_1": [
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z_ENTRY",
            "zone_name":      "Main Entrance",
            "zone_type":      "ENTRANCE",
            "is_revenue_zone": "No",
            "y_range":        (0.0, 0.5),
            "x_range":        (0.0, 1.0),
        },
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z01",
            "zone_name":      "Entry Display",
            "zone_type":      "DISPLAY",
            "is_revenue_zone": "Yes",
            "y_range":        (0.5, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "CAM_2": [
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z02",
            "zone_name":      "Left Shelf",
            "zone_type":      "SHELF",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 0.5),
            "x_range":        (0.0, 0.5),
        },
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z03",
            "zone_name":      "Center Display",
            "zone_type":      "DISPLAY",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 0.5),
            "x_range":        (0.5, 1.0),
        },
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z04",
            "zone_name":      "Right Aisle",
            "zone_type":      "SHELF",
            "is_revenue_zone": "Yes",
            "y_range":        (0.5, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "CAM_3": [
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z05",
            "zone_name":      "Skincare Aisle",
            "zone_type":      "SHELF",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 0.5),
            "x_range":        (0.0, 1.0),
        },
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z06",
            "zone_name":      "Lipstick Aisle",
            "zone_type":      "SHELF",
            "is_revenue_zone": "Yes",
            "y_range":        (0.5, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "CAM_4": [
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z_BILLING_01",
            "zone_name":      "Billing Counter Queue",
            "zone_type":      "BILLING",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "CAM_5": [
        {
            "zone_id":        f"PURPLLE_BLR_1008_Z_EXIT",
            "zone_name":      "Exit Area",
            "zone_type":      "EXIT",
            "is_revenue_zone": "No",
            "y_range":        (0.0, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
}

# ── Store 2 zone config ─────────────────────────────────────────────────────
STORE2_ZONE_CONFIG = {
    "S2_CAM_ENTRY1": [
        {
            "zone_id":        "PURPLLE_MUM_1076_Z_ENTRY",
            "zone_name":      "Main Entrance",
            "zone_type":      "ENTRANCE",
            "is_revenue_zone": "No",
            "y_range":        (0.0, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "S2_CAM_ENTRY2": [
        {
            "zone_id":        "PURPLLE_MUM_1076_Z_ENTRY_B",
            "zone_name":      "Side Entrance",
            "zone_type":      "ENTRANCE",
            "is_revenue_zone": "No",
            "y_range":        (0.0, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "S2_CAM_ZONE": [
        {
            "zone_id":        "PURPLLE_MUM_1076_Z01",
            "zone_name":      "Left Shelf",
            "zone_type":      "SHELF",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 0.5),
            "x_range":        (0.0, 0.5),
        },
        {
            "zone_id":        "PURPLLE_MUM_1076_Z02",
            "zone_name":      "Center Display",
            "zone_type":      "DISPLAY",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 0.5),
            "x_range":        (0.5, 1.0),
        },
        {
            "zone_id":        "PURPLLE_MUM_1076_Z03",
            "zone_name":      "Right Aisle",
            "zone_type":      "SHELF",
            "is_revenue_zone": "Yes",
            "y_range":        (0.5, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
    "S2_CAM_BILLING": [
        {
            "zone_id":        "PURPLLE_MUM_1076_Z_BILLING_01",
            "zone_name":      "Billing Counter Queue",
            "zone_type":      "BILLING",
            "is_revenue_zone": "Yes",
            "y_range":        (0.0, 1.0),
            "x_range":        (0.0, 1.0),
        },
    ],
}

# ── Detection ───────────────────────────────────────────────────────────────
YOLO_MODEL        = "yolov8n.pt"      # n=nano (fast), swap to yolov8s.pt for better accuracy
CONFIDENCE_THRESH = float(os.getenv("CONFIDENCE", 0.4))
IOU_THRESH        = 0.45
CLASSES           = [0]               # COCO class 0 = person only
DEVICE            = "cpu"             # swap to "cuda" if GPU available

# ── Tracking ────────────────────────────────────────────────────────────────
TRACKER_CONFIG    = "bytetrack.yaml"
MAX_DISAPPEARED   = 30               # frames before track is considered gone
RE_ENTRY_COOLDOWN = 5.0              # seconds — same person re-entry window

# ── Entry/Exit line (per camera, as fraction of frame height) ───────────────
ENTRY_LINE_Y_FRACTION = {
    "CAM_1": 0.55,
    "CAM_2": 0.50,
    "CAM_3": 0.50,
    "CAM_4": 0.50,
    "CAM_5": 0.55,
    # Store 2
    "S2_CAM_ENTRY1":  0.55,
    "S2_CAM_ENTRY2":  0.55,
    "S2_CAM_ZONE":    0.50,
    "S2_CAM_BILLING": 0.50,
}

# ── Staff detection heuristic ───────────────────────────────────────────────
STAFF_DWELL_THRESHOLD_SEC = 600     # 10 minutes

# ── Anomaly thresholds ──────────────────────────────────────────────────────
CROWD_SURGE_THRESHOLD    = 10       # more than N people at once = surge
LOITERING_THRESHOLD_SEC  = 120      # person stationary > 2 min = loitering
EMPTY_STORE_THRESHOLD    = 0        # 0 customers = empty store event
QUEUE_THRESHOLD          = 3        # >= N people in checkout = queue forming
QUEUE_WINDOW_SEC         = 30       # time window for queue detection
BOUNCE_THRESHOLD_SEC     = 60       # dwell < 60s = bounce visitor

# ── API ─────────────────────────────────────────────────────────────────────
API_HOST = "0.0.0.0"
API_PORT = 8000

# ── Store capacity & health benchmarks ──────────────────────────────
STORE_CAPACITY           = 30       # max safe occupancy
HEALTH_BENCHMARKS = {
    "conversion_rate_good": 20.0,     # industry avg
    "bounce_rate_warn":     50.0,     # > 50% bounces = bad
    "avg_dwell_good_sec":   180,      # 3 min+
    "footfall_good":        40,       # daily minimum
}

# ── AI / LLM ───────────────────────────────────────────────────────
OPENAI_MODEL      = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_MAX_TOKENS = 1200
