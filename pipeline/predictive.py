"""
pipeline/predictive.py
Predictive analytics for store intelligence.
Uses statistical methods (scipy) — no heavy ML needed.
"""

import numpy as np
from scipy.stats import linregress
from collections import Counter, defaultdict
from typing import Dict, List, Optional
from loguru import logger


def predict_next_hour_footfall(hourly_counts: List[int]) -> dict:
    """
    Predict footfall for the next hour based on trend.
    Uses simple linear regression on hourly bins.
    """
    if not hourly_counts or len(hourly_counts) < 2:
        return {
            "predicted_footfall": 0,
            "confidence_pct": 0.0,
            "trend": "insufficient_data",
            "trend_rate": 0.0,
        }

    x = np.arange(len(hourly_counts), dtype=float)
    y = np.array(hourly_counts, dtype=float)

    slope, intercept, r_value, _, std_err = linregress(x, y)
    next_x = len(hourly_counts)
    predicted = max(0, int(round(slope * next_x + intercept)))
    confidence = round(abs(r_value) * 100, 1)

    return {
        "predicted_footfall": predicted,
        "confidence_pct": confidence,
        "trend": "increasing" if slope > 0.5 else "decreasing" if slope < -0.5 else "stable",
        "trend_rate": round(float(slope), 2),
        "next_hour_index": next_x,
    }


def predict_peak_hour(hourly_counts: List[int], start_hour: int = 10) -> dict:
    """
    Identify and predict peak hours from hourly distribution.
    """
    if not hourly_counts:
        return {"peak_hour": None, "peak_count": 0, "distribution": []}

    peak_idx = int(np.argmax(hourly_counts))
    peak_hour = start_hour + peak_idx

    # Build distribution
    distribution = []
    for i, count in enumerate(hourly_counts):
        h = start_hour + i
        distribution.append({
            "hour": f"{h:02d}:00",
            "footfall": int(count),
            "is_peak": i == peak_idx,
        })

    # Predict tomorrow's peak (same hour, +10% weekend adjustment)
    return {
        "peak_hour": f"{peak_hour:02d}:00",
        "peak_count": int(hourly_counts[peak_idx]),
        "predicted_tomorrow_peak": f"{peak_hour:02d}:00",
        "weekend_projected_peak": int(hourly_counts[peak_idx] * 1.3),
        "distribution": distribution,
    }


def predict_conversion_trend(
    hourly_footfall: List[int],
    hourly_buyers: List[int],
) -> dict:
    """
    Predict conversion rate trend direction.
    """
    if not hourly_footfall or not hourly_buyers:
        return {"trend": "insufficient_data", "hourly_rates": []}

    min_len = min(len(hourly_footfall), len(hourly_buyers))
    hourly_rates = []
    for i in range(min_len):
        ff = hourly_footfall[i]
        rate = round((hourly_buyers[i] / ff * 100), 1) if ff > 0 else 0.0
        hourly_rates.append(rate)

    if len(hourly_rates) < 2:
        return {
            "trend": "insufficient_data",
            "hourly_rates": hourly_rates,
            "current_rate": hourly_rates[-1] if hourly_rates else 0,
        }

    x = np.arange(len(hourly_rates), dtype=float)
    y = np.array(hourly_rates, dtype=float)
    slope, intercept, r_value, _, _ = linregress(x, y)

    return {
        "trend": "improving" if slope > 0.5 else "declining" if slope < -0.5 else "stable",
        "slope": round(float(slope), 2),
        "confidence_pct": round(abs(r_value) * 100, 1),
        "current_rate": hourly_rates[-1],
        "predicted_next_hour_rate": round(max(0, min(100, slope * len(hourly_rates) + intercept)), 1),
        "hourly_rates": hourly_rates,
    }


def get_hourly_footfall_from_events(events: List[dict]) -> List[int]:
    """Extract hourly footfall counts from events."""
    entry_events = [e for e in events if e["event_type"] in ("person_entered", "entry")]
    if not entry_events:
        return []

    # Bin by hour (using video timestamp)
    hour_counts = Counter()
    for e in entry_events:
        hour = int(e["timestamp_s"] // 3600)
        hour_counts[hour] += 1

    if not hour_counts:
        return []

    max_hour = max(hour_counts.keys())
    return [hour_counts.get(h, 0) for h in range(max_hour + 1)]


def get_all_predictions(events: List[dict], sales_df=None) -> dict:
    """
    Master function: run all predictions and return combined results.
    """
    hourly = get_hourly_footfall_from_events(events)

    next_hour = predict_next_hour_footfall(hourly)
    peak = predict_peak_hour(hourly)

    # Conversion trend (if sales data available)
    conversion_trend = {"trend": "no_sales_data"}
    if sales_df is not None and not sales_df.empty:
        try:
            s = sales_df.copy()
            s["hour"] = s["order_time"].dt.hour
            
            if "customer_number" in s.columns:
                hourly_buyers_series = (
                    s[s["customer_number"] != 1000000000]
                    .groupby("hour")["customer_number"]
                    .nunique()
                )
            else:
                hourly_buyers_series = (
                    s.groupby("hour")["order_id"]
                    .nunique()
                )
                
            # Align with footfall hours
            hourly_buyers = [int(hourly_buyers_series.get(h, 0)) for h in range(len(hourly))]
            conversion_trend = predict_conversion_trend(hourly, hourly_buyers)
        except Exception as e:
            logger.warning(f"Conversion trend prediction failed: {e}")

    return {
        "next_hour_footfall": next_hour,
        "peak_analysis": peak,
        "conversion_trend": conversion_trend,
        "data_points_used": len(hourly),
    }
