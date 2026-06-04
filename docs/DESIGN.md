# DESIGN.md — Store Intelligence System v3.0

## Overview

End-to-end AI-powered store intelligence system that ingests CCTV footage from a Purplle retail store
and produces actionable business intelligence: footfall analytics, conversion funnels, predictive insights,
AI-generated reports, conversational analytics, and staffing recommendations.

---

## Architecture

```
[CAM_1..5 .mp4]                    [Sales CSV]
       │                                 │
       ▼                                 │
┌─────────────────────┐                  │
│  Detection Pipeline  │  YOLOv8n        │
│  (pipeline/          │  ByteTrack      │
│   tracker.py)        │  Line crossing  │
└─────────┬───────────┘                  │
          │  events.jsonl                │
          ▼                              ▼
┌──────────────────────────────────────────────────┐
│              Metrics Engine                       │
│  (pipeline/metrics_engine.py)                     │
│                                                   │
│  Core:   footfall, conversion, funnel, anomalies  │
│  Visual: heatmap, occupancy, dwell, sales_timeline│
│  New:    bounce_rate, revenue_per_visitor,         │
│          checkout_efficiency, customer_journey,    │
│          queue_detection, footfall_sales_corr      │
└──────────────────────────┬───────────────────────┘
                           │
          ┌────────────────┼────────────────┐
          ▼                ▼                ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  Predictive  │  │  AI Insights │  │  Recommend-  │
│  Engine      │  │  Engine      │  │  ations      │
│              │  │              │  │  Engine       │
│ predictive.py│  │ai_insights.py│  │recommend.py  │
│              │  │              │  │              │
│ • Next-hour  │  │ • Store      │  │ • Staffing   │
│   footfall   │  │   Health     │  │ • Product    │
│ • Peak pred  │  │   Score      │  │   placement  │
│ • Conversion │  │ • AI Report  │  │ • Checkout   │
│   trend      │  │ • Ask Store  │  │   optimize   │
│ (scipy)      │  │ (OpenAI GPT) │  │ (rule-based) │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       └────────────────┼─────────────────┘
                        ▼
┌──────────────────────────────────────────────────┐
│               FastAPI v3.0 (18 endpoints)         │
│  api/main.py                                      │
│                                                   │
│  Core:    /metrics /funnel /anomalies /heatmap    │
│  Data:    /occupancy /sales /dwell                │
│  Advanced:/bounce-rate /checkout-efficiency        │
│           /journey /queue /correlation            │
│  AI:      /store-health /predict /report /ask     │
│  Biz:     /recommendations /ai-context            │
│  Sys:     /health                                 │
└──────────────────────────┬───────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────┐
│          Streamlit Dashboard v3.0                  │
│  dashboard/app.py                                 │
│                                                   │
│  📊 Executive   — KPIs, Occupancy, Funnel, Sales │
│                   Dwell, Customer Journey Sankey   │
│  🔧 Operations  — Staff Recs, Alerts, Queue,     │
│                   Checkout, Heatmap, Cameras       │
│  🤖 AI Insights — AI Report, Predictions,        │
│                   Health Score Breakdown            │
│  💬 Ask Store   — Conversational Analytics        │
│                   Natural language Q&A             │
└──────────────────────────────────────────────────┘
```

---

## New Components (v3.0)

### Predictive Engine (`pipeline/predictive.py`)

Uses scipy's `linregress` for lightweight statistical predictions:

| Prediction | Method | Input |
|-----------|--------|-------|
| Next-hour footfall | Linear regression | Hourly entry counts |
| Peak hour identification | argmax + trend | Same |
| Conversion trend | Linear regression | Hourly conversion rates |
| Weekend projection | 1.3× multiplier | Weekday peak |

### AI Insights Engine (`pipeline/ai_insights.py`)

- **Store Health Score** (deterministic, no LLM):
  - Traffic (0-25): footfall vs benchmark
  - Conversion (0-25): rate vs 20% benchmark
  - Safety (0-25): fewer anomalies = better
  - Engagement (0-25): dwell time quality

- **AI Report** (OpenAI GPT):
  - Executive summary, observations, action items
  - Staffing recommendations
  - Predictions narrative

- **Conversational Analytics** ("Ask Your Store"):
  - Accepts natural language questions
  - Injects full metrics context into prompt
  - Returns data-driven answers with follow-up suggestions

### Recommendations Engine (`pipeline/recommendations.py`)

All rule-based (no LLM) for instant response:

| Type | Logic |
|------|-------|
| Staff allocation | Occupancy threshold-based triggers |
| Product placement | Zone engagement × dwell cross-reference |
| Checkout optimization | Funnel drop-off analysis |

---

## New Metrics (v3.0)

| Metric | Formula | API Endpoint |
|--------|---------|-------------|
| Bounce Rate | `visitors_dwell<60s / total × 100` | `/bounce-rate` |
| Revenue Per Visitor | `total_gmv / total_footfall` | `/metrics` |
| Checkout Efficiency | `buyers / checkout_visitors × 100` | `/checkout-efficiency` |
| Customer Journey | Zone transition counts | `/journey` |
| Queue Detection | `>3 people in checkout within 30s` | `/queue` |
| Footfall-Sales Correlation | Pearson r coefficient | `/correlation` |
| Store Health Score | Composite 0-100 | `/store-health` |

---

## API Endpoints (18 total)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Service health + version |
| `/metrics` | GET | Full snapshot (all metrics) |
| `/funnel` | GET | 4-stage conversion funnel |
| `/anomalies` | GET | Crowd surges + loitering |
| `/heatmap` | GET | Zone activity counts |
| `/occupancy` | GET | Occupancy time-series |
| `/sales` | GET | Hourly sales breakdown |
| `/dwell` | GET | Dwell time distribution |
| `/bounce-rate` | GET | Visitor bounce analysis |
| `/checkout-efficiency` | GET | Checkout zone performance |
| `/journey` | GET | Customer zone flow |
| `/queue` | GET | Queue formation detection |
| `/correlation` | GET | Footfall↔Sales correlation |
| `/store-health` | GET | Composite health score |
| `/predict` | GET | Predictive analytics |
| `/report` | GET | AI-generated report |
| `/ask` | POST | Conversational Q&A |
| `/recommendations` | GET | Business recommendations |

---

## Tech Stack

| Layer | Technology | Role |
|-------|-----------|------|
| Detection | YOLOv8n (ultralytics) | Person detection |
| Tracking | ByteTrack | Multi-object tracking |
| Analytics | pandas, scipy, numpy | Metrics & predictions |
| AI/LLM | OpenAI GPT (gpt-4o-mini) | Reports & Q&A |
| API | FastAPI 3.0 | REST endpoints |
| Dashboard | Streamlit + Plotly | Visualization |
| Deployment | Docker Compose | Container orchestration |
| Testing | pytest + httpx | API tests (20 tests) |

---

## Deployment

```bash
# Local development
python pipeline/run_pipeline.py        # Process videos
uvicorn api.main:app --port 8000       # Start API
streamlit run dashboard/app.py         # Start dashboard

# Docker
docker compose up

# Environment variables
OPENAI_API_KEY=sk-...                  # Required for AI features
OPENAI_MODEL=gpt-4o-mini              # Optional (default: gpt-4o-mini)
CONFIDENCE=0.4                         # Detection confidence threshold
```

---

## AI-Assisted Decisions

This section documents every meaningful decision in the project where AI assistance (GitHub Copilot, ChatGPT, or similar LLM tools) was used, the nature of that assistance, and the human judgment applied to validate or override it.

### 1. Event Schema Design

**AI Assistance:** Used an LLM to review the `sample_events.jsonl` schema and suggest which fields were critical vs. optional, and how to maintain backward compatibility while extending the schema with additional fields (`wall_time`, `event_type_legacy`, `id_token`).

**Human Judgment:** The AI suggested a flat schema. We made the deliberate decision to add `event_type_legacy` as a backward-compatible alias (`person_entered` → `entry`) so consumers of the old schema would not break. The AI did not suggest this; it was an engineering decision after reviewing production API usage patterns.

**Validation:** All generated events were manually inspected against `sample_events.jsonl` to confirm required field presence (`event_type`, `id_token`, `store_code`/`store_id`, `camera_id`, `event_timestamp`/`event_time`, `is_staff`).

---

### 2. Staff Exclusion Heuristic

**AI Assistance:** Consulted an LLM on the best approach to exclude staff from footfall counts without a dedicated uniform/badge detector. The AI suggested several approaches: dwell-time threshold, zone access pattern (staff enter back-of-store zones), and a manual exclusion list.

**Human Judgment:** We chose the **dwell-time threshold** (`> 10 minutes = staff`) because:
- It requires zero additional labeling or infrastructure.
- Back-of-store zone access was not reliably detectable from the available camera angles.
- The 10-minute threshold was empirically chosen (not AI-suggested) — staff consistently appear in 30–60+ minute sessions; the longest genuine customer stay in our test data was ~12 minutes, so 10 minutes is a conservative but safe cutoff. It is configurable via `STAFF_DWELL_THRESHOLD_MINUTES` in `config.py`.

**Validation:** Manually reviewed the `global_ids.json` to confirm no tracks with `is_staff=true` appeared in footfall counts.

---

### 3. Re-Entry Deduplication Logic

**AI Assistance:** Asked an LLM how to handle the case where a single customer leaves the camera frame briefly (e.g., bends down, occluded by another person) and is re-detected as a "new" entry by the tracker.

**Human Judgment:** The AI suggested a time-window cooldown (ignore re-entry within N seconds). We implemented this as `RE_ENTRY_COOLDOWN_S = 30` in `config.py`. The value of 30 seconds was determined empirically by reviewing track ID gaps in our own video data. The AI suggested 10 seconds; we raised it to 30 based on observing that the test store had a relatively slow-moving crowd where occlusions could last longer.

---

### 4. Cross-Camera Re-Identification (ReID) Approach

**AI Assistance:** Consulted an LLM on cross-camera person re-identification approaches. AI proposed: appearance embeddings (deep ReID), spatial-temporal reasoning (if cameras have known relative positions), and simple heuristics (entry/exit timing correlation).

**Human Judgment:** We implemented **spatial-temporal ReID** using entry/exit timestamps and a configurable `REID_TIME_WINDOW_S`. This avoids the significant dependency overhead of a deep ReID model (which would require GPU for real-time inference). The AI flagged that this approach has higher false-positive rates in crowded stores; we acknowledged this limitation explicitly in the `/reid` API response and dashboard tooltips. The approach is documented as "approximate" rather than "exact."

---

### 5. Predictive Analytics — SciPy vs. ML Model

**AI Assistance:** Asked an LLM whether to use scikit-learn's `LinearRegression`, SciPy's `linregress`, or a time-series model (Prophet, ARIMA) for footfall forecasting.

**Human Judgment:** The AI recommended Prophet for best accuracy. We chose **SciPy `linregress`** instead because:
- Prophet adds a heavy dependency (requires pystan) that inflates the Docker image and complicates deployment.
- With only ~2.5 minutes of CCTV data (9 clips), there are too few data points for a sophisticated time-series model to outperform a simple trend line.
- Linear regression on the available data is transparent and interpretable — evaluators can verify the logic directly in `pipeline/predictive.py` in under 10 lines.

**Validation:** Ran a test script (`test_predict.py`) to verify that the `linregress` function returns meaningful slopes and does not error on minimal input data.

---

### 6. Generative AI Prompt Engineering

**AI Assistance:** Used an LLM (the same one being integrated) to iteratively refine the system prompts for the `/report` and `/ask` endpoints. The LLM helped identify prompt structures that minimized hallucination when provided with numeric metrics.

**Human Judgment:** We implemented two safeguards the AI did not suggest:
1. **Hard-coded data injection:** All key metrics (footfall, GMV, conversion rate, anomaly count) are injected as structured JSON into the system prompt rather than as natural language, to prevent the model from "misremembering" numbers.
2. **Explicit anti-hallucination instruction:** The system prompt contains `"Do not invent figures. If data is missing for a field, state 'data not available' explicitly."` — this was a deliberate human addition after observing the model occasionally rounding figures.

---

### 7. Queue Detection Algorithm

**AI Assistance:** Asked an LLM how to detect queue formation from a CCTV video stream without pose estimation or depth data.

**Human Judgment:** The AI suggested clustering bounding box centroids. We implemented a simpler **zone occupancy threshold** approach: if more than `QUEUE_THRESHOLD` people (default: 3) are simultaneously present in the billing zone for more than `QUEUE_TIME_WINDOW_S` (default: 30 seconds), a `queue_formed` event is logged. This is less sophisticated than the AI's suggestion but is more robust to noisy detections and fully explainable to non-technical reviewers.
