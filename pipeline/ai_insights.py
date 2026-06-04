"""
pipeline/ai_insights.py
AI-powered store intelligence — uses OpenAI GPT for:
  • Autonomous store reports
  • Conversational analytics ("Ask Your Store")
  • Store health narrative
"""

import json
from typing import Optional
from loguru import logger

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config import OPENAI_MODEL, OPENAI_MAX_TOKENS, STORE_NAME, STORE_DATE


# ── System Prompts ──────────────────────────────────────────────────────────

REPORT_SYSTEM = f"""You are a senior retail intelligence analyst for Purplle, a beauty & personal care retail chain.
Store: {STORE_NAME} | Date: {STORE_DATE}

You generate executive-quality store intelligence reports from CCTV analytics + POS data.

RULES:
1. Be specific — cite exact numbers from the data
2. Give 3 actionable recommendations with estimated business impact
3. Compute a Store Health Score (0-100) with 4 sub-scores:
   - Traffic (0-25): based on footfall vs benchmark of 40/day
   - Conversion (0-25): based on conversion rate vs 20% benchmark  
   - Safety (0-25): fewer anomalies = better score
   - Engagement (0-25): longer dwell times = better
4. Use ₹ for currency
5. Format with markdown headers, bullet points, and bold numbers
6. Keep it under 400 words
7. End with "Predicted Peak Tomorrow" section"""

CONVERSATIONAL_SYSTEM = f"""You are an AI store manager assistant for Purplle beauty retail store at {STORE_NAME}.
You have access to real-time store data from CCTV analytics and POS systems.
Date: {STORE_DATE}

RULES:
1. Always cite specific numbers from the provided data
2. Give actionable recommendations, not just observations
3. If asked about something not in the data, say so honestly
4. Suggest 2-3 follow-up questions the manager might want to ask
5. Use ₹ for currency values
6. Keep answers concise (under 250 words)
7. Be conversational but professional
8. Reference zone names: 🚪 Entrance Zone, 🛍️ Mid Floor, 💳 Checkout Zone"""


def _get_openai_client():
    """Lazy-load OpenAI client."""
    try:
        from openai import OpenAI
        return OpenAI()
    except ImportError:
        logger.error("openai package not installed. Run: pip install openai")
        return None
    except Exception as e:
        logger.error(f"OpenAI client init failed: {e}")
        return None


def _call_llm(system: str, user_prompt: str, max_tokens: int = None) -> Optional[str]:
    """Call OpenAI API with error handling."""
    client = _get_openai_client()
    if client is None:
        return None

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            max_tokens=max_tokens or OPENAI_MAX_TOKENS,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"OpenAI API call failed: {e}")
        return None


# ── Store Health Score (Deterministic — no LLM needed) ──────────────────────

def compute_store_health_score(context: dict) -> dict:
    """
    Deterministic Store Health Score (0-100).
    No LLM call — pure math for speed and reliability.
    """
    scores = {}

    # Traffic score (0-25)
    footfall = context.get("footfall", {}).get("total_footfall", 0)
    scores["traffic"] = min(25, int(footfall * 25 / 50))  # 50 visitors = perfect

    # Conversion score (0-25)
    conv = context.get("conversion", {}).get("conversion_rate_pct", 0) or 0
    scores["conversion"] = min(25, int(conv * 25 / 30))  # 30% = perfect

    # Safety score (0-25) — fewer anomalies = better
    anomaly_count = len(context.get("anomalies", []))
    scores["safety"] = max(0, 25 - (anomaly_count * 5))

    # Engagement score (0-25) — based on dwell distribution
    dwell_buckets = context.get("dwell_distribution", [])
    if dwell_buckets:
        total = sum(b["count"] for b in dwell_buckets) or 1
        long_stays = sum(b["count"] for b in dwell_buckets if b["range"] in ("3-5 min", ">5 min"))
        scores["engagement"] = min(25, int((long_stays / total) * 60))
    else:
        scores["engagement"] = 12  # neutral default

    total_score = sum(scores.values())

    if total_score >= 85:
        grade = "Excellent"
    elif total_score >= 70:
        grade = "Good"
    elif total_score >= 50:
        grade = "Fair"
    else:
        grade = "Needs Attention"

    return {
        "overall_score": total_score,
        "grade": grade,
        "breakdown": scores,
        "max_possible": 100,
    }


# ── AI Store Report ──────────────────────────────────────────────────────────

def generate_store_report(context: dict) -> dict:
    """
    Generate comprehensive AI-powered store intelligence report.
    Returns dict with health_score (deterministic) + narrative (LLM).
    """
    health = compute_store_health_score(context)

    # Build the prompt with all metrics
    prompt = f"""Analyze this store data and generate a comprehensive intelligence report.

STORE METRICS:
- Total Footfall: {context.get('footfall', {}).get('total_footfall', 0)}
- Total Buyers: {context.get('conversion', {}).get('total_buyers', 0)}
- Conversion Rate: {context.get('conversion', {}).get('conversion_rate_pct', 0)}%
- Total GMV: ₹{context.get('conversion', {}).get('total_gmv', 0):,.0f}
- Avg Basket Value: ₹{context.get('conversion', {}).get('avg_basket_value', 0):,.0f}
- Peak Occupancy: {context.get('peak_occupancy', 0)} customers (at {context.get('peak_time_s', 0):.0f}s into recording)
- Avg Occupancy: {context.get('avg_occupancy', 0)}
- Most Active Zone: {context.get('top_zone', 'unknown')}
- Anomalies Detected: {len(context.get('anomalies', []))}
- Dwell Distribution: {json.dumps(context.get('dwell_distribution', []))}
- Per-Camera Entries: {json.dumps(context.get('footfall', {}).get('by_camera', {}))}
- Store Health Score: {health['overall_score']}/100 ({health['grade']})
- Health Breakdown: Traffic={health['breakdown']['traffic']}/25, Conversion={health['breakdown']['conversion']}/25, Safety={health['breakdown']['safety']}/25, Engagement={health['breakdown']['engagement']}/25

PREDICTIONS (if available):
{json.dumps(context.get('predictions', {}), indent=2)}

DATA SCOPE (state this plainly, do not apologize):
{json.dumps(context.get('provenance', {}), indent=2)}
Vision metrics come from the CCTV sample window; sales come from the full POS day.
Use 'conversion_rate_estimate_pct' (normalized) when discussing conversion, and
briefly note that the raw rate is not directly comparable across these scopes.

Generate:
1. **Store Health Score** analysis with breakdown
2. **Executive Summary** (3 sentences)
3. **Key Observations** (4 bullet points with specific numbers)
4. **Immediate Action Items** (3 things store manager should do TODAY)
5. **Staffing Recommendations** (based on peak times)
6. **Predictions** for next shift/tomorrow
7. **Opportunities** (2 longer-term improvements)"""

    narrative = _call_llm(REPORT_SYSTEM, prompt)

    if narrative is None:
        narrative = _generate_fallback_report(context, health)

    return {
        "health_score": health,
        "narrative": narrative,
        "generated_by": OPENAI_MODEL,
    }


def _generate_fallback_report(context: dict, health: dict) -> str:
    """Rule-based fallback when LLM is unavailable."""
    footfall = context.get("footfall", {}).get("total_footfall", 0)
    conv_rate = context.get("conversion", {}).get("conversion_rate_pct", 0) or 0
    gmv = context.get("conversion", {}).get("total_gmv", 0)
    peak = context.get("peak_occupancy", 0)
    top_zone = context.get("top_zone", "unknown")
    anomalies = len(context.get("anomalies", []))

    return f"""## 🏪 Store Intelligence Report — {STORE_NAME}
**Date:** {STORE_DATE} | **Health Score:** {health['overall_score']}/100 ({health['grade']})

### Executive Summary
The store recorded **{footfall} visitors** with a **{conv_rate:.1f}% conversion rate** and total GMV of **₹{gmv:,.0f}**.
Peak occupancy reached **{peak} simultaneous customers**. The most active zone was **{top_zone.replace('_', ' ')}**.

### Key Observations
- 👣 **Footfall:** {footfall} total visitors tracked across all cameras
- 📈 **Conversion:** {conv_rate:.1f}% ({"above" if conv_rate > 20 else "below"} industry benchmark of 20%)
- 🏔️ **Peak Traffic:** {peak} customers at once
- ⚠️ **Anomalies:** {anomalies} detected

### Immediate Actions
1. {"Add 1 cashier during peak hours" if peak > 5 else "Current staffing is adequate for traffic levels"}
2. {"Investigate crowd surge event — ensure floor manager is alerted" if anomalies > 0 else "No anomalies — maintain current operations"}
3. Focus high-margin product placement in **{top_zone.replace('_', ' ')}** (highest engagement zone)

### Staffing Recommendation
{"🔴 Consider adding staff during peak periods" if peak > 8 else "🟢 Current staffing levels appear adequate for observed traffic"}
"""


# ── Conversational Analytics ("Ask Your Store") ─────────────────────────────

def answer_store_question(question: str, context: dict) -> dict:
    """
    Answer a natural-language question about the store using metrics context.
    """
    context_str = f"""CURRENT STORE DATA:
- Footfall: {context.get('footfall', {}).get('total_footfall', 0)} visitors
- Buyers: {context.get('conversion', {}).get('total_buyers', 0)}
- Conversion Rate: {context.get('conversion', {}).get('conversion_rate_pct', 0)}%
- Total GMV: ₹{context.get('conversion', {}).get('total_gmv', 0):,.0f}
- Avg Basket Value: ₹{context.get('conversion', {}).get('avg_basket_value', 0):,.0f}
- Peak Occupancy: {context.get('peak_occupancy', 0)} customers at once
- Avg Occupancy: {context.get('avg_occupancy', 0)}
- Most Active Zone: {context.get('top_zone', 'unknown')}
- Anomalies: {json.dumps(context.get('anomalies', []))}
- Dwell Distribution: {json.dumps(context.get('dwell_distribution', []))}
- Per-Camera Entries: {json.dumps(context.get('footfall', {}).get('by_camera', {}))}
- Store Health Score: {context.get('health_score', {}).get('overall_score', 'N/A')}/100
- Predictions: {json.dumps(context.get('predictions', {}))}"""

    prompt = f"""{context_str}

MANAGER'S QUESTION: {question}

Answer the question using the data above. Be specific and actionable."""

    answer = _call_llm(CONVERSATIONAL_SYSTEM, prompt, max_tokens=800)

    if answer is None:
        answer = f"⚠️ AI service is currently unavailable. Here are the raw metrics:\n\n" \
                 f"- Footfall: {context.get('footfall', {}).get('total_footfall', 0)}\n" \
                 f"- Conversion: {context.get('conversion', {}).get('conversion_rate_pct', 0)}%\n" \
                 f"- GMV: ₹{context.get('conversion', {}).get('total_gmv', 0):,.0f}\n" \
                 f"\nPlease check your OPENAI_API_KEY environment variable."

    return {
        "question": question,
        "answer": answer,
        "model": OPENAI_MODEL,
        "data_sources": ["cctv_events", "pos_sales", "metrics_engine"],
    }
