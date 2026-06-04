"""
pipeline/recommendations.py
Business recommendation engine — staffing, product placement, checkout.
Rule-based (no LLM) for speed and reliability.
"""

from typing import Dict, List
from collections import defaultdict
from loguru import logger


def recommend_staffing(
    occupancy_timeline: List[dict],
    sales_hourly: List[dict] = None,
) -> List[dict]:
    """
    Based on occupancy patterns, recommend staff deployment.
    Returns time-stamped recommendations sorted by priority.
    """
    recommendations = []
    seen_times = set()

    for point in occupancy_timeline:
        occ = point.get("occupancy", 0)
        t = point.get("t", 0)

        # Bucket into 5-minute windows to avoid duplicate recommendations
        bucket = int(t // 300) * 300
        if bucket in seen_times:
            continue

        if occ >= 10:
            seen_times.add(bucket)
            recommendations.append({
                "time_s": t,
                "time_display": _format_time(t),
                "action": "Deploy additional cashier + floor assistant",
                "reason": f"High occupancy: {occ} customers simultaneously",
                "priority": "critical",
                "icon": "🔴",
                "estimated_impact": "+20% checkout throughput",
            })
        elif occ >= 6:
            seen_times.add(bucket)
            recommendations.append({
                "time_s": t,
                "time_display": _format_time(t),
                "action": "Deploy 1 additional cashier",
                "reason": f"Elevated occupancy: {occ} customers",
                "priority": "high",
                "icon": "🟡",
                "estimated_impact": "+15% checkout throughput",
            })
        elif occ >= 4:
            seen_times.add(bucket)
            recommendations.append({
                "time_s": t,
                "time_display": _format_time(t),
                "action": "Floor staff should assist browsing customers",
                "reason": f"Moderate traffic: {occ} customers",
                "priority": "medium",
                "icon": "🟢",
                "estimated_impact": "+8% conversion rate",
            })

    # Sort by priority level
    priority_order = {"critical": 0, "high": 1, "medium": 2}
    recommendations.sort(key=lambda r: priority_order.get(r["priority"], 3))

    # Add sales-based recommendations if available
    if sales_hourly:
        best_hour = max(sales_hourly, key=lambda x: x.get("gmv", 0))
        recommendations.append({
            "time_s": 0,
            "time_display": best_hour.get("hour", "Unknown"),
            "action": f"Ensure full staffing at {best_hour.get('hour', '?')}",
            "reason": f"Highest sales hour: ₹{best_hour.get('gmv', 0):,.0f} GMV",
            "priority": "high",
            "icon": "💰",
            "estimated_impact": "Maximize revenue capture",
        })

    return recommendations


def suggest_product_placement(zone_data: List[dict], dwell_data: dict) -> List[dict]:
    """
    Cross-reference zone engagement with dwell time to suggest
    optimal product placement.
    """
    suggestions = []

    if not zone_data:
        return suggestions

    # Find highest-traffic zone
    top_zone = zone_data[0]  # already sorted by count
    zone_labels = {
        "entrance_zone": "🚪 Entrance Zone",
        "mid_floor": "🛍️ Mid Floor",
        "checkout_zone": "💳 Checkout Zone",
    }

    suggestions.append({
        "action": f"Place high-margin products in {zone_labels.get(top_zone['zone'], top_zone['zone'])}",
        "reason": f"Highest traffic: {top_zone['count']} detections",
        "expected_impact": "Increase impulse purchases by 10-15%",
        "priority": "high",
        "icon": "📦",
    })

    # Check bounce rate from dwell data
    buckets = dwell_data.get("buckets", [])
    if buckets:
        total = sum(b["count"] for b in buckets) or 1
        quick_exits = next((b["count"] for b in buckets if b["range"] == "<1 min"), 0)
        bounce_pct = round(quick_exits / total * 100)

        if bounce_pct > 40:
            suggestions.append({
                "action": "Improve entrance display and signage",
                "reason": f"{bounce_pct}% of visitors leave within 1 minute",
                "expected_impact": "Reduce bounce rate by 15-20%",
                "priority": "high",
                "icon": "🚪",
            })

    # Checkout zone optimization
    checkout_traffic = next(
        (z["count"] for z in zone_data if z["zone"] == "checkout_zone"), 0
    )
    total_traffic = sum(z["count"] for z in zone_data) or 1
    checkout_pct = round(checkout_traffic / total_traffic * 100)

    if checkout_pct < 30:
        suggestions.append({
            "action": "Add directional signage guiding customers toward checkout",
            "reason": f"Only {checkout_pct}% of traffic reaches checkout zone",
            "expected_impact": "Improve checkout reach by 10%",
            "priority": "medium",
            "icon": "➡️",
        })
    elif checkout_pct > 50:
        suggestions.append({
            "action": "Expand product displays in mid-floor to slow checkout rush",
            "reason": f"{checkout_pct}% of traffic is at checkout — potential congestion",
            "expected_impact": "Better traffic distribution, reduced wait times",
            "priority": "medium",
            "icon": "🔄",
        })

    return suggestions


def checkout_optimization(
    zone_data: List[dict],
    funnel_data: dict,
    occupancy_data: dict,
) -> dict:
    """
    Analyze checkout efficiency and suggest optimizations.
    """
    stages = funnel_data.get("stages", [])
    if len(stages) < 4:
        return {"efficiency": None, "recommendations": []}

    reached_checkout = stages[2]["count"]
    purchased = stages[3]["count"]
    checkout_conv = round(purchased / reached_checkout * 100, 1) if reached_checkout > 0 else 0

    # Checkout-specific drop-off
    dropped = reached_checkout - purchased
    drop_pct = round(dropped / reached_checkout * 100, 1) if reached_checkout > 0 else 0

    peak_occ = occupancy_data.get("peak_occupancy", 0)
    estimated_wait = round(peak_occ * 2.5, 1)  # ~2.5 min per customer at checkout

    recommendations = []
    if drop_pct > 30:
        recommendations.append({
            "action": "Reduce checkout friction",
            "detail": f"{drop_pct}% drop-off at checkout ({dropped} customers lost)",
            "suggestion": "Consider mobile billing or express checkout counter",
            "icon": "⚡",
        })
    if estimated_wait > 10:
        recommendations.append({
            "action": "Open additional billing counter during peak",
            "detail": f"Estimated peak wait time: {estimated_wait:.0f} minutes",
            "suggestion": "Deploy self-checkout kiosk for small purchases",
            "icon": "⏱️",
        })
    if checkout_conv < 70:
        recommendations.append({
            "action": "Investigate checkout abandonment",
            "detail": f"Only {checkout_conv}% of checkout visitors complete purchase",
            "suggestion": "Staff should proactively assist customers at checkout",
            "icon": "👋",
        })

    return {
        "checkout_conversion_pct": checkout_conv,
        "drop_off_pct": drop_pct,
        "estimated_peak_wait_min": estimated_wait,
        "recommendations": recommendations,
    }


def get_all_recommendations(
    zone_data: List[dict],
    dwell_data: dict,
    funnel_data: dict,
    occupancy_data: dict,
    occupancy_timeline: List[dict] = None,
    sales_hourly: List[dict] = None,
) -> dict:
    """Master function: get all recommendations."""
    return {
        "staffing": recommend_staffing(
            occupancy_timeline or occupancy_data.get("timeline", []),
            sales_hourly,
        ),
        "product_placement": suggest_product_placement(zone_data, dwell_data),
        "checkout": checkout_optimization(zone_data, funnel_data, occupancy_data),
    }


def _format_time(seconds: float) -> str:
    """Convert seconds to readable time."""
    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}h {m:02d}m"
    return f"{m}m {s:02d}s"
