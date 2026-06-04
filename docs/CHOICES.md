# CHOICES.md — Engineering Decisions and Trade-offs

## 1. Why YOLOv8 for detection?

**Decision:** YOLOv8n (nano variant)  
**Alternatives considered:** YOLOv5, Faster R-CNN, MobileNet SSD

**Reasoning:**
- YOLOv8 has the best accuracy-vs-speed ratio for CPU inference
- Native `.track()` method integrates ByteTrack without extra glue code
- Pre-trained on COCO with class 0 = person, zero fine-tuning needed
- Nano variant runs ~15 FPS on CPU — fast enough for 2-2.5 min clips

**Trade-off:** YOLOv8n misses some detections at distance/occlusion. YOLOv8m would be more accurate but 3× slower. For a hackathon submission on CPU, nano is the right call.

---

## 2. Why ByteTrack over DeepSORT or SORT?

**Decision:** ByteTrack (via ultralytics TRACKER_CONFIG)  
**Alternatives considered:** DeepSORT, SORT, StrongSORT

**Reasoning:**
- ByteTrack handles low-confidence detections (occluded people) better than SORT
- No ReID model needed — ByteTrack is purely motion-based, runs fast on CPU
- DeepSORT needs a separate ReID embedding model — extra dependency, slower
- ByteTrack is now the standard tracker used with YOLOv8 in production

**Trade-off:** Without ReID, track IDs break across long occlusions (>30 frames). This can cause a single person to be counted twice. Mitigated by the `RE_ENTRY_COOLDOWN` dedup logic.

---

## 3. Virtual line vs zone-based entry counting

**Decision:** Virtual horizontal line crossing  
**Alternatives considered:** Full zone polygons (shapely), door ROI detection

**Reasoning:**
- Line crossing is simple, fast, and interpretable
- Requires only the person's centroid Y coordinate — no bounding box geometry
- Easy to calibrate per camera by setting `ENTRY_LINE_Y_FRACTION` in config
- Zone polygons would be more precise but require manual annotation per camera

**Trade-off:** Line crossing can be fooled if someone moves parallel to the line without crossing it. Acceptable for a store entrance where most movement is perpendicular.

---

## 4. JSONL (newline-delimited JSON) for events

**Decision:** Append-only JSONL file  
**Alternatives considered:** SQLite, Redis, in-memory list, Kafka

**Reasoning:**
- JSONL is readable, debuggable, and requires zero infrastructure
- Append-only writes are safe across multiple parallel camera threads
- Easy to replay, filter, and inspect with standard tools
- For a ~5 camera, ~2.5 min clip system, file I/O is not a bottleneck

**Trade-off:** Not suitable for real-time streaming (Kafka would be needed for live CCTV). For this hackathon (batch processing of recorded clips), JSONL is the right level of complexity.

---

## 5. Conversion rate formula choice

**Decision:** `unique_buyers / footfall_count * 100`  
**Alternative:** `orders_count / footfall_count`

**Reasoning:**
- Unique buyers is more meaningful than order count — one person buying twice shouldn't inflate conversion
- Excludes `customer_number = 1000000000` which is the generic "Guest" placeholder
- This matches industry standard retail conversion metric definition

**Trade-off:** We can't perfectly match video tracks to customer IDs — this is a known limitation. The conversion rate is an approximation: we count video footfall against sales system buyers, trusting both data sources refer to the same time window.

---

## 6. Staff detection via dwell time heuristic

**Decision:** Flag tracks > 10 minutes as staff  
**Alternatives considered:** Uniform detection, manual exclusion list

**Reasoning:**
- No staff badge/uniform detection model available
- 10-minute threshold reliably distinguishes staff (present all day) from longest-staying customers
- Simple, deterministic, and debuggable

**Trade-off:** A customer who spends 15 minutes in the store would be incorrectly flagged as staff. Threshold is configurable in `config.py` — can be raised/lowered based on store type.

---

## 7. FastAPI over Flask or Django

**Decision:** FastAPI  
**Reasoning:**
- Automatic OpenAPI docs at `/docs` — evaluators can test endpoints in browser
- Async by default — better for serving multiple concurrent dashboard polls
- Pydantic validation built in
- Much faster to write than Django for a pure API

---

## 8. Streamlit over Grafana or custom React

**Decision:** Streamlit  
**Reasoning:**
- Zero frontend code — pure Python
- Auto-refresh with `time.sleep` + `st.rerun()`
- Plotly integration out of the box
- Grafana requires a running metrics backend (Prometheus/InfluxDB) — too much infra for this scope

**Trade-off:** Streamlit is not production-grade for high-traffic dashboards. For a store intelligence system used by 1-5 store managers, it's perfectly appropriate.

---

## 9. Event Schema Design

**Decision:** Extended JSONL schema with backward-compatible legacy aliases

The schema follows the `sample_events.jsonl` spec and adds optional enrichment fields:

| Field | Required | Source | Notes |
|-------|----------|--------|-------|
| `event_type` | ✅ Yes | Pipeline | `entry`, `exit`, `zone_entered`, `zone_exited`, `queue_completed`, `queue_abandoned` |
| `id_token` | ✅ Yes | Pipeline | Format: `ID_XXXXX`. Unique per person per store. |
| `store_code` | ✅ Yes (entry/exit) | `config.py` | Format: `store_1008`, `store_1076` |
| `store_id` | ✅ Yes (zone events) | `config.py` | Format: `ST1008`, `ST1076` |
| `camera_id` | ✅ Yes | `config.py` | Format: `CAM_1` .. `CAM_5`, `S2_CAM_ENTRANCE` |
| `event_timestamp` | ✅ Yes (entry/exit) | Pipeline | ISO 8601, UTC |
| `event_time` | ✅ Yes (zone events) | Pipeline | ISO 8601, UTC |
| `is_staff` | ✅ Yes | Heuristic | `true` if dwell > 10 min |
| `zone_id` | Zone events | `config.py` | Format: `PURPLLE_{CITY}_{STORE}_{ZONE}` |
| `zone_hotspot_x/y` | Zone events | Centroid | Pixel coordinates of person centroid in frame |
| `dwell_seconds` | `zone_exited` only | Pipeline | Time between zone_entered and zone_exited |
| `wall_time` | Optional | System clock | UTC wall-clock at event write time (for debugging) |
| `event_type_legacy` | Optional | Pipeline | Backward compat alias (`person_entered`, `person_exited`) |

**Schema Decisions:**
1. **Dual timestamp fields (`event_timestamp` vs `event_time`):** `event_timestamp` is used for `entry`/`exit` events (matching sample schema exactly). `event_time` is used for `zone_*` events (also matching sample schema). We maintain both to precisely mirror the provided sample.

2. **`store_code` vs `store_id`:** `entry`/`exit` events use `store_code` (`store_1008`). `zone_*` events use `store_id` (`ST1008`). This exactly mirrors the sample schema's conventions — both formats refer to the same store.

3. **`queue_event_id` as UUID:** Queue events include a UUID `queue_event_id` to uniquely identify queue sessions for deduplication in downstream systems — matching the sample schema's `queue_completed` and `queue_abandoned` events.

---

## 10. API Architecture Decisions

**Decision:** Resource-oriented REST API with a single aggregated `/metrics` endpoint plus granular sub-endpoints

**Design Philosophy:**

```
GET /metrics          ← Full snapshot (all computed metrics at once)
GET /funnel           ← Specific metric (for targeted queries)
GET /predict          ← Derived analytics (heavier computation)
POST /ask             ← Action endpoint (NLP query → GPT response)
```

**Why a single `/metrics` aggregator endpoint?**
The dashboard makes ~12 API calls on load. To avoid waterfall latency, `/metrics` bundles all computed metrics into a single response. The Streamlit dashboard primarily uses this endpoint. Individual granular endpoints (`/funnel`, `/dwell`, `/heatmap` etc.) exist for:
- Direct API consumers who only need specific data
- External integrations
- API documentation clarity (evaluators can test each metric independently at `/docs`)

**Why no authentication/rate-limiting?**
This is a hackathon internal tool. Authentication would add complexity without evaluation value. In a production deployment, we would add API key auth via FastAPI's `Depends` middleware.

**Why synchronous endpoints over WebSocket streaming?**
The underlying data source (`events.jsonl`) is a static batch file. Real-time streaming via WebSockets would add complexity without benefit — the file does not change during a dashboard session. A `Cache-Control: max-age=120` style TTL on the Streamlit side achieves equivalent UX.

**Versioning strategy:** The API is at `v3.0` (tracked in `/health` response). No URL versioning (`/v1/`, `/v2/`) was implemented for this hackathon scope, but the `version` field in the health response enables future consumers to detect breaking changes.
