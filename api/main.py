"""
api/main.py — Store Intelligence API v3.0
Full-featured REST API with:
  • Core metrics (footfall, conversion, funnel, anomalies, heatmap)
  • Advanced metrics (occupancy, dwell, bounce, checkout efficiency)
  • AI intelligence (store health, report, ask, predictions)
  • Business recommendations (staffing, product placement, checkout)
  • Customer journey analytics
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from loguru import logger
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from pipeline.metrics_engine import (
    load_events, load_sales,
    get_footfall_metrics, get_conversion_metrics,
    get_funnel, get_anomalies, get_heatmap, get_all_metrics,
    get_occupancy_timeline, get_sales_timeline,
    get_dwell_distribution, get_ai_context,
    get_bounce_rate, get_revenue_per_visitor,
    get_checkout_efficiency, get_customer_journey,
    get_queue_detection, get_footfall_sales_correlation,
    get_data_provenance, get_reid_summary,
)
from pipeline.predictive import get_all_predictions
from pipeline.ai_insights import (
    compute_store_health_score, generate_store_report,
    answer_store_question,
)
from pipeline.recommendations import get_all_recommendations
from config import EVENTS_FILE, STORE_NAME, STORE_DATE, STORE_ID

app = FastAPI(
    title="Store Intelligence API",
    description=(
        "AI-powered store analytics from CCTV footage + POS data.\n\n"
        "**Purplle Tech Challenge 2026** — Store Intelligence System\n\n"
        "Features: Footfall, Conversion Funnel, Predictive Analytics, "
        "AI Reports, Conversational Analytics, Staffing Recommendations"
    ),
    version="3.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request models ──────────────────────────────────────────────────────────

class AskRequest(BaseModel):
    question: str


# ═══════════════════════════════════════════════════════════════════════════════
# CORE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/health")
def health():
    events_ready = EVENTS_FILE.exists()
    return {
        "status": "ok",
        "store": STORE_NAME,
        "date": STORE_DATE,
        "events_file_ready": events_ready,
        "events_count": sum(1 for _ in open(EVENTS_FILE)) if events_ready else 0,
        "api_version": "3.0.0",
    }


@app.get("/metrics")
def metrics():
    """Full snapshot: all metrics in one call."""
    try:
        return {"status": "ok", "data": get_all_metrics()}
    except Exception as e:
        logger.error(f"/metrics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/funnel")
def funnel():
    try:
        events = load_events()
        sales = load_sales()
        return {"status": "ok", "data": get_funnel(events, sales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/anomalies")
def anomalies():
    try:
        events = load_events()
        data = get_anomalies(events)
        return {"status": "ok", "count": len(data), "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/heatmap")
def heatmap():
    try:
        return {"status": "ok", "data": get_heatmap(load_events())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/occupancy")
def occupancy():
    """Time-series occupancy data for peak mountain chart."""
    try:
        return {"status": "ok", "data": get_occupancy_timeline(load_events())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sales")
def sales():
    """Hourly sales breakdown from POS CSV."""
    try:
        return {"status": "ok", "data": get_sales_timeline(load_sales())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/dwell")
def dwell():
    """Customer dwell time distribution buckets."""
    try:
        return {"status": "ok", "data": get_dwell_distribution(load_events())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# ADVANCED METRICS ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/bounce-rate")
def bounce_rate():
    """Percentage of visitors who stay less than 60 seconds."""
    try:
        return {"status": "ok", "data": get_bounce_rate(load_events())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/checkout-efficiency")
def checkout_efficiency():
    """Of people reaching checkout zone, how many purchased?"""
    try:
        events = load_events()
        sales = load_sales()
        return {"status": "ok", "data": get_checkout_efficiency(events, sales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/journey")
def journey():
    """Customer zone-to-zone transitions for Sankey diagram."""
    try:
        return {"status": "ok", "data": get_customer_journey(load_events())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/queue")
def queue():
    """Detect queue formation events in checkout zone."""
    try:
        return {"status": "ok", "data": get_queue_detection(load_events())}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/reid")
def reid():
    """Cross-camera re-identification summary: unique people + multi-camera matches."""
    try:
        return {"status": "ok", "data": get_reid_summary()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/provenance")
def provenance():
    """Data-scope transparency: CCTV sample window vs full-day POS sales."""
    try:
        events = load_events()
        sales = load_sales()
        return {"status": "ok", "data": get_data_provenance(events, sales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/correlation")
def correlation():
    """Hourly footfall-to-sales correlation analysis."""
    try:
        events = load_events()
        sales = load_sales()
        return {"status": "ok", "data": get_footfall_sales_correlation(events, sales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# AI INTELLIGENCE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/store-health")
def store_health():
    """Composite Store Health Score (0-100) with breakdown. Deterministic — no LLM."""
    try:
        events = load_events()
        sales = load_sales()
        context = get_ai_context(events, sales)
        return {"status": "ok", "data": compute_store_health_score(context)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/predict")
def predict():
    """Predictive analytics: next-hour footfall, peak prediction, conversion trend."""
    try:
        events = load_events()
        sales = load_sales()
        return {"status": "ok", "data": get_all_predictions(events, sales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/report")
def report():
    """AI-generated store intelligence report (via OpenAI GPT)."""
    try:
        events = load_events()
        sales = load_sales()
        context = get_ai_context(events, sales)

        # Inject predictions into context
        predictions = get_all_predictions(events, sales)
        context["predictions"] = predictions

        result = generate_store_report(context)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error(f"/report error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/ask")
def ask(req: AskRequest):
    """
    Conversational analytics — Ask Your Store.
    POST with {"question": "Why were sales low today?"}
    """
    try:
        events = load_events()
        sales = load_sales()
        context = get_ai_context(events, sales)

        # Inject health score and predictions
        context["health_score"] = compute_store_health_score(context)
        context["predictions"] = get_all_predictions(events, sales)

        result = answer_store_question(req.question, context)
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error(f"/ask error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/ai-context")
def ai_context():
    """Full structured context dict for AI insight generation."""
    try:
        events = load_events()
        sales = load_sales()
        return {"status": "ok", "data": get_ai_context(events, sales)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# RECOMMENDATIONS ENDPOINT
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/recommendations")
def recommendations():
    """
    Business recommendations: staffing, product placement, checkout optimization.
    Rule-based (no LLM) for instant response.
    """
    try:
        events = load_events()
        sales = load_sales()

        heatmap_data = get_heatmap(events)
        dwell_data = get_dwell_distribution(events)
        funnel_data = get_funnel(events, sales)
        occupancy_data = get_occupancy_timeline(events)
        sales_tl = get_sales_timeline(sales)

        result = get_all_recommendations(
            zone_data=heatmap_data.get("zones", []),
            dwell_data=dwell_data,
            funnel_data=funnel_data,
            occupancy_data=occupancy_data,
            occupancy_timeline=occupancy_data.get("timeline", []),
            sales_hourly=sales_tl.get("hourly", []),
        )
        return {"status": "ok", "data": result}
    except Exception as e:
        logger.error(f"/recommendations error: {e}")
        raise HTTPException(status_code=500, detail=str(e))