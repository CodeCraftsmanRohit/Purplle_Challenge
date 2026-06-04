"""
tests/test_api.py
Comprehensive tests for all API endpoints.
Run: pytest tests/ -v
"""

import json
import pytest
from pathlib import Path
from fastapi.testclient import TestClient

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from api.main import app

client = TestClient(app)


# ═══════════════════════════════════════════════════════════════════════════════
# CORE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "events_file_ready" in data
    assert "api_version" in data
    assert data["api_version"] == "3.0.0"


def test_metrics_returns_200():
    r = client.get("/metrics")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "data" in data


def test_metrics_has_required_keys():
    r = client.get("/metrics")
    data = r.json()["data"]
    # Original keys
    assert "footfall" in data
    assert "conversion" in data
    assert "funnel" in data
    assert "anomalies" in data
    # New keys
    assert "bounce_rate" in data
    assert "revenue_per_visitor" in data
    assert "checkout_efficiency" in data
    assert "journey" in data
    assert "queue_detection" in data
    assert "correlation" in data


def test_funnel_stages():
    r = client.get("/funnel")
    assert r.status_code == 200
    stages = r.json()["data"]["stages"]
    assert len(stages) == 4
    counts = [s["count"] for s in stages]
    assert counts[0] >= counts[-1]


def test_anomalies_is_list():
    r = client.get("/anomalies")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["data"], list)
    assert "count" in data


def test_heatmap_has_zones():
    r = client.get("/heatmap")
    assert r.status_code == 200
    zones = r.json()["data"]["zones"]
    assert isinstance(zones, list)


def test_conversion_rate_in_range():
    r = client.get("/metrics")
    conv = r.json()["data"]["conversion"]["conversion_rate_pct"]
    if conv is not None:
        assert 0.0 <= conv <= 100.0


# ═══════════════════════════════════════════════════════════════════════════════
# ADVANCED METRICS ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_occupancy():
    r = client.get("/occupancy")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "timeline" in data
    assert "peak_occupancy" in data
    assert isinstance(data["peak_occupancy"], (int, float))


def test_dwell():
    r = client.get("/dwell")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "buckets" in data


def test_bounce_rate():
    r = client.get("/bounce-rate")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "bounce_rate_pct" in data
    assert 0 <= data["bounce_rate_pct"] <= 100


def test_checkout_efficiency():
    r = client.get("/checkout-efficiency")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "checkout_efficiency_pct" in data
    assert "checkout_visitors" in data


def test_journey():
    r = client.get("/journey")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "transitions" in data
    assert "zone_visits" in data
    assert "total_tracked" in data
    assert isinstance(data["transitions"], list)


def test_queue():
    r = client.get("/queue")
    assert r.status_code == 200
    data = r.json()["data"]
    assert isinstance(data, list)


def test_correlation():
    r = client.get("/correlation")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "hourly" in data


# ═══════════════════════════════════════════════════════════════════════════════
# AI INTELLIGENCE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

def test_store_health():
    r = client.get("/store-health")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "overall_score" in data
    assert "grade" in data
    assert "breakdown" in data
    assert 0 <= data["overall_score"] <= 100
    assert data["grade"] in ["Excellent", "Good", "Fair", "Needs Attention"]
    # Breakdown has 4 components
    bd = data["breakdown"]
    assert "traffic" in bd
    assert "conversion" in bd
    assert "safety" in bd
    assert "engagement" in bd


def test_predict():
    r = client.get("/predict")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "next_hour_footfall" in data
    assert "peak_analysis" in data
    assert "conversion_trend" in data


def test_ai_context():
    r = client.get("/ai-context")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "footfall" in data
    assert "conversion" in data
    assert "bounce_rate" in data
    assert "revenue_per_visitor" in data


def test_ask_endpoint():
    """Test conversational analytics endpoint (doesn't require API key)."""
    r = client.post("/ask", json={"question": "What is the footfall?"})
    assert r.status_code == 200
    data = r.json()["data"]
    assert "question" in data
    assert "answer" in data
    assert data["question"] == "What is the footfall?"


# ═══════════════════════════════════════════════════════════════════════════════
# RECOMMENDATIONS ENDPOINT
# ═══════════════════════════════════════════════════════════════════════════════

def test_recommendations():
    r = client.get("/recommendations")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "staffing" in data
    assert "product_placement" in data
    assert "checkout" in data
    assert isinstance(data["staffing"], list)
    assert isinstance(data["product_placement"], list)


def test_recommendations_checkout_has_fields():
    r = client.get("/recommendations")
    checkout = r.json()["data"]["checkout"]
    assert "checkout_conversion_pct" in checkout
    assert "drop_off_pct" in checkout
    assert "estimated_peak_wait_min" in checkout
    assert "recommendations" in checkout


# ═══════════════════════════════════════════════════════════════════════════════
# EDGE CASES
# ═══════════════════════════════════════════════════════════════════════════════

def test_health_score_components_sum():
    """Health score breakdown should sum to overall score."""
    r = client.get("/store-health")
    data = r.json()["data"]
    bd = data["breakdown"]
    expected = sum(bd.values())
    assert data["overall_score"] == expected


def test_funnel_is_monotonically_decreasing():
    """Funnel counts should decrease at each stage."""
    r = client.get("/funnel")
    stages = r.json()["data"]["stages"]
    counts = [s["count"] for s in stages]
    for i in range(1, len(counts)):
        assert counts[i] <= counts[i-1], f"Funnel stage {i} count ({counts[i]}) > stage {i-1} ({counts[i-1]})"
