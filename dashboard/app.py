"""
dashboard/app.py — Store Intelligence Dashboard v3.0
World-class Streamlit dashboard with:
  • Executive View (KPIs, Store Health, Occupancy, Funnel)
  • Operations View (Staff Recs, Alerts, Queue, Heatmap)
  • AI Insights View (Auto-report, Predictions)
  • Ask Your Store (Conversational Analytics)
"""

import os
import sys
import time
import json
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import API_PORT, STORE_NAME, STORE_DATE, LAYOUTS_DIR, STORE2_LAYOUT_PNG, STORE_LAYOUT_PNG

# On Render, set API_URL env var to the deployed API service URL.
# Locally falls back to localhost.
API_BASE = os.environ.get("API_URL", f"http://localhost:{API_PORT}")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Store Intelligence — Purplle",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Premium CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Lato:wght@400;700&family=Roboto:wght@600&family=Spline+Sans+Mono&display=swap');

    :root {
        --bg-color: #FAF9F5;
        --surface-color: #FFFFFF;
        --clay-accent: #CC785C;
        --clay-deep: #B25C3F;
        --sage-success: #6B7F62;
        --ink-text: #1A1915;
        --muted-text: #6E6A60;
        --line-color: #E5E0D4;
        --clay-soft: #F3E2D9;
    }

    /* Global */
    .main .block-container { padding-top: 1rem; max-width: 1400px; }
    html, body, [class*="css"] { 
        font-family: 'Lato', sans-serif; 
        color: var(--ink-text) !important; 
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Roboto', sans-serif !important;
        font-weight: 600 !important;
        color: var(--ink-text) !important;
    }

    /* Override Streamlit Backgrounds */
    .stApp { background-color: var(--bg-color); }
    header { background-color: transparent !important; }

    /* KPI cards */
    div[data-testid="metric-container"] {
        background: var(--surface-color);
        border: 1px solid var(--line-color);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.03);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.06);
        border-color: var(--clay-soft);
    }
    div[data-testid="metric-container"] label {
        color: var(--muted-text) !important;
        font-family: 'Lato', sans-serif;
        font-size: 13px !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        font-family: 'Spline Sans Mono', monospace !important;
        font-size: 1.8rem !important;
        color: var(--clay-deep) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: var(--surface-color);
        border-radius: 12px;
        padding: 4px;
        border: 1px solid var(--line-color);
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Lato', sans-serif;
        font-size: 14px;
        font-weight: 700;
        padding: 10px 20px;
        border-radius: 10px;
        color: var(--muted-text);
    }
    .stTabs [aria-selected="true"] {
        background: var(--clay-soft) !important;
        color: var(--clay-deep) !important;
    }

    /* Health score gauge */
    .health-score {
        text-align: center;
        padding: 20px;
        background: var(--surface-color);
        border-radius: 20px;
        border: 1px solid var(--line-color);
        box-shadow: 0 4px 15px rgba(0,0,0,0.03);
    }
    .health-number {
        font-family: 'Spline Sans Mono', monospace;
        font-size: 4rem;
        font-weight: 800;
        color: var(--clay-deep);
        line-height: 1.1;
    }
    .health-grade {
        font-size: 1.3rem;
        font-weight: 700;
        margin-top: 4px;
        color: var(--ink-text);
    }
    .health-bar {
        height: 8px;
        border-radius: 4px;
        margin: 8px 0;
        background-color: var(--clay-accent);
    }

    /* AI report box */
    .ai-report {
        background: var(--surface-color);
        border-left: 4px solid var(--clay-accent);
        border-radius: 12px;
        padding: 24px;
        margin: 12px 0;
        color: var(--ink-text);
        font-size: 15px;
        line-height: 1.5;
        box-shadow: 0 2px 10px rgba(0,0,0,0.03);
        border-right: 1px solid var(--line-color);
        border-top: 1px solid var(--line-color);
        border-bottom: 1px solid var(--line-color);
    }
    .ai-report h2, .ai-report h3 { color: var(--clay-deep); font-family: 'Roboto', sans-serif; }
    .ai-report strong { color: var(--clay-deep); font-weight: 700; }
    .ai-report ul { padding-left: 20px; }

    /* Recommendation cards */
    .rec-card {
        background: var(--surface-color);
        border: 1px solid var(--line-color);
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
    }
    .rec-priority-critical { border-left: 4px solid var(--clay-accent); }
    .rec-priority-high { border-left: 4px solid #ffa502; }
    .rec-priority-medium { border-left: 4px solid var(--sage-success); }

    /* Chat messages */
    .chat-user {
        background: var(--clay-soft);
        border-radius: 16px 16px 4px 16px;
        padding: 14px 18px;
        margin: 8px 0;
        color: var(--clay-deep);
        font-weight: 700;
        max-width: 80%;
        margin-left: auto;
    }
    .chat-ai {
        background: var(--surface-color);
        border: 1px solid var(--line-color);
        border-radius: 16px 16px 16px 4px;
        padding: 14px 18px;
        margin: 8px 0;
        color: var(--ink-text);
        line-height: 1.5;
    }

    /* Section headers */
    .section-header {
        font-family: 'Roboto', sans-serif;
        font-size: 20px;
        font-weight: 600;
        color: var(--ink-text);
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 2px solid var(--line-color);
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏪 Store Intelligence")
    st.caption(f"{STORE_NAME}")
    st.caption(f"📅 {STORE_DATE}")
    st.divider()

    refresh = st.slider("⏱ Auto-refresh (s)", 10, 300, 60)
    st.divider()

    st.markdown("#### 🔗 Quick Links")
    st.markdown(f"📄 [API Docs]({API_BASE}/docs)")
    st.markdown(f"📊 [Full Metrics]({API_BASE}/metrics)")
    st.markdown(f"🤖 [AI Context]({API_BASE}/ai-context)")
    st.markdown(f"📈 [Predictions]({API_BASE}/predict)")

    st.divider()
    st.markdown("#### ⚙️ System")
    st.caption("Pipeline: YOLOv8 + ByteTrack")
    st.caption("AI Engine: OpenAI GPT")
    st.caption("Backend: FastAPI v3.0")
    st.caption("Multi-store: Store 1 & Store 2")
    st.caption("Purplle Tech Challenge 2026")


# ── Data fetching ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=refresh)
def fetch(endpoint: str):
    try:
        r = requests.get(f"{API_BASE}/{endpoint}", timeout=10)
        r.raise_for_status()
        return r.json().get("data", {})
    except Exception as e:
        st.error(f"API error ({endpoint}): {e}")
        return {}


def post_api(endpoint: str, data: dict):
    try:
        r = requests.post(f"{API_BASE}/{endpoint}", json=data, timeout=30)
        r.raise_for_status()
        return r.json().get("data", {})
    except Exception as e:
        st.error(f"API error ({endpoint}): {e}")
        return {}


# Fetch all data
metrics       = fetch("metrics")
health_data   = fetch("store-health")
predictions   = fetch("predict")
recs_data     = fetch("recommendations")
reid_data     = fetch("reid")
provenance    = fetch("provenance")

if not metrics:
    st.warning("⏳ Waiting for pipeline to finish processing videos...")
    st.info("Run: `python pipeline/run_pipeline.py` then `uvicorn api.main:app --port 8000`")
    st.stop()

footfall      = metrics.get("footfall", {})
conversion    = metrics.get("conversion", {})
occupancy     = metrics.get("occupancy", {})
sales_tl      = metrics.get("sales_timeline", {})
dwell_data    = metrics.get("dwell", {})
heatmap_data  = metrics.get("heatmap", {})
funnel_data   = metrics.get("funnel", {})
bounce_data   = metrics.get("bounce_rate", {})
rpv_data      = metrics.get("revenue_per_visitor", {})
checkout_eff  = metrics.get("checkout_efficiency", {})
journey_data  = metrics.get("journey", {})
queue_data    = metrics.get("queue_detection", [])
corr_data     = metrics.get("correlation", {})
anomalies     = metrics.get("anomalies", [])


# ── Header ────────────────────────────────────────────────────────────────────
header_left, header_right = st.columns([3, 1])
with header_left:
    st.markdown("# 🏪 Store Intelligence Dashboard")
    st.caption(f"{STORE_NAME} — {STORE_DATE} | Powered by AI + Computer Vision")
with header_right:
    score = health_data.get("overall_score", 0)
    grade = health_data.get("grade", "N/A")
    color = "#2ed573" if score >= 70 else "#ffa502" if score >= 50 else "#ff4757"
    st.markdown(f"""
    <div class="health-score">
        <div style="font-size: 11px; color: #8b8fa3; text-transform: uppercase; letter-spacing: 1px;">Store Health</div>
        <div class="health-number">{score}</div>
        <div class="health-grade" style="color: {color};">{grade}</div>
        <div class="health-bar" style="background: linear-gradient(90deg, {color} {score}%, #333 {score}%);"></div>
    </div>
    """, unsafe_allow_html=True)

st.divider()


# ── Data-scope honesty banner ─────────────────────────────────────────────────
# Purplle supplied short CCTV sample clips while sales cover the full POS day.
# We make that mismatch explicit instead of presenting a single blended number.
if provenance:
    cctv_min  = provenance.get("cctv_window_min", 0)
    sales_min = provenance.get("sales_window_min", 0)
    s_start   = provenance.get("sales_start", "?")
    s_end     = provenance.get("sales_end", "?")
    n_cams    = provenance.get("cameras", 0)
    st.info(
        f"📋 **Data scope (transparent):** Footfall, occupancy, dwell & journey "
        f"come from **{n_cams} CCTV sample clips (~{cctv_min} min)**. "
        f"Sales (GMV, orders, buyers) come from the **full POS day "
        f"({s_start}–{s_end}, ~{sales_min} min)**. "
        f"Conversion below is shown as a **scope-normalized estimate** — the raw "
        f"ratio is not directly comparable across these windows."
    )


# ── KPI Row ───────────────────────────────────────────────────────────────
comparability = conversion.get("comparability", {})
conv_estimate = conversion.get("conversion_rate_estimate_pct")
conv_raw      = conversion.get("conversion_rate_pct", 0) or 0
conv_display  = conv_estimate if conv_estimate is not None else conv_raw

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("👣 Footfall",       footfall.get("total_footfall", 0), help="Unique people across cameras (ReID) when available; else entry-cam count")
c2.metric("🛍️ Buyers",        conversion.get("total_buyers", 0), help="Unique buyers (full POS day)")
c3.metric(
    "📈 Conversion (est.)",
    f"{conv_display:.1f}%",
    help=(
        "Scope-normalized estimate: full-day buyers vs footfall projected to "
        "the sales window. Raw (not comparable) rate shown below."
    ),
)
c4.metric("💰 Revenue (NMV)",   f"₹{conversion.get('total_gmv', 0):,.0f}")
c5.metric("💡 Rev/Visitor",    f"₹{rpv_data.get('revenue_per_visitor', 0):,.0f}")
c6.metric("🚪 Bounce Rate",    f"{bounce_data.get('bounce_rate_pct', 0):.0f}%")

if conv_estimate is not None:
    st.caption(
        f"ℹ️ Raw conversion (full-day buyers ÷ sample-window visitors) = "
        f"**{conv_raw:.1f}%** — not directly comparable; shown for transparency only."
    )

st.divider()


# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Executive",
    "🔧 Operations",
    "🏗️ Store Layout",
    "🤖 AI Insights",
    "💬 Ask Your Store",
])


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — EXECUTIVE VIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    exec_left, exec_right = st.columns(2)

    # ── Occupancy Mountain Chart ──
    with exec_left:
        st.markdown('<div class="section-header">📈 Store Occupancy Over Time</div>', unsafe_allow_html=True)

        timeline = occupancy.get("timeline", [])
        peak_occ = occupancy.get("peak_occupancy", 0)
        peak_t   = occupancy.get("peak_time_s", 0)
        avg_occ  = occupancy.get("avg_occupancy", 0)

        if timeline:
            df_occ = pd.DataFrame(timeline)
            peak_row = df_occ.loc[df_occ["occupancy"].idxmax()]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df_occ["t"], y=df_occ["occupancy"],
                mode="lines", fill="tozeroy",
                fillcolor="rgba(108, 99, 255, 0.2)",
                line=dict(color="#6C63FF", width=3),
                name="Occupancy",
                hovertemplate="<b>Time:</b> %{x:.1f}s<br><b>Customers:</b> %{y}<extra></extra>",
            ))
            fig.add_trace(go.Scatter(
                x=[peak_row["t"]], y=[peak_row["occupancy"]],
                mode="markers+text",
                marker=dict(size=14, color="#ff4757", symbol="star"),
                text=[f"  Peak: {int(peak_row['occupancy'])}"],
                textposition="top right",
                textfont=dict(size=12, color="#ff4757"),
                name="Peak",
            ))
            fig.add_hline(y=avg_occ, line_dash="dash", line_color="#ffa502",
                          annotation_text=f"Avg: {avg_occ}", annotation_position="top left")
            fig.update_layout(
                height=320, margin=dict(l=0, r=0, t=10, b=0),
                legend=dict(orientation="h", y=1.1),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                xaxis_title="Time (seconds)", yaxis_title="Customers",
            )
            fig.update_xaxes(gridcolor="rgba(255,255,255,0.04)")
            fig.update_yaxes(gridcolor="rgba(0,0,0,0.04)", rangemode="nonnegative")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No occupancy data yet.")

        # ── Popular Times (Google Maps Style) ──
        st.markdown('<div class="section-header" style="margin-top: 24px;">📊 Popular Times</div>', unsafe_allow_html=True)
        hourly = sales_tl.get("hourly", [])
        if hourly:
            df_h = pd.DataFrame(hourly)
            if not df_h.empty:
                peak_idx = df_h["orders"].idxmax()
                colors = ["#A8A296"] * len(df_h)
                colors[peak_idx] = "#CC785C" # Clay accent for peak
                
                fig2 = go.Figure()
                fig2.add_trace(go.Bar(
                    x=df_h["hour"], 
                    y=df_h["orders"],
                    marker_color=colors,
                    marker_line_width=0,
                    width=0.5,
                    hovertemplate="<b>%{x}</b><br>Activity level: %{y}<extra></extra>",
                ))
                fig2.update_layout(
                    height=180,
                    margin=dict(l=0, r=0, t=10, b=0),
                    plot_bgcolor="rgba(0,0,0,0)", 
                    paper_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(showgrid=False, showline=False, zeroline=False, tickcolor="rgba(0,0,0,0)", tickfont=dict(color="#6E6A60", size=12)),
                    yaxis=dict(showgrid=False, showline=False, showticklabels=False, zeroline=False),
                    showlegend=False,
                )
                try:
                    # Supported in newer plotly versions for rounded bars
                    fig2.update_traces(marker_cornerradius=8)
                except Exception:
                    pass
                st.plotly_chart(fig2, use_container_width=True)

    # ── Conversion Funnel ──
    with exec_right:
        st.markdown('<div class="section-header">🛒 Customer Conversion Funnel</div>', unsafe_allow_html=True)

        if funnel_data and funnel_data.get("stages"):
            stages = funnel_data["stages"]
            df_f = pd.DataFrame(stages)
            fig = go.Figure(go.Funnel(
                y=df_f["stage"], x=df_f["count"],
                textinfo="value+percent initial",
                marker_color=["#6C63FF", "#8B83FF", "#AAA3FF", "#C9C4FF"],
                connector={"line": {"color": "#333", "width": 1}},
            ))
            fig.update_layout(
                height=320, margin=dict(l=0, r=0, t=10, b=0),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)

            # Drop-off table
            rows = []
            for i in range(1, len(stages)):
                prev = stages[i-1]["count"]
                curr = stages[i]["count"]
                lost = prev - curr
                rows.append({
                    "From → To": f"{stages[i-1]['stage']} → {stages[i]['stage']}",
                    "Dropped": lost,
                    "Drop %": f"{round(lost/prev*100, 1) if prev else 0}%",
                })
            st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    # ── Sales & Footfall Row ──
    sales_left, sales_right = st.columns(2)

    with sales_left:
        st.markdown('<div class="section-header">💰 Hourly Sales Breakdown</div>', unsafe_allow_html=True)
        hourly = sales_tl.get("hourly", [])
        if hourly:
            df_h = pd.DataFrame(hourly)
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=df_h["hour"], y=df_h["gmv"],
                name="GMV (₹)", marker_color="#6C63FF",
                hovertemplate="<b>%{x}</b><br>GMV: ₹%{y:,.0f}<extra></extra>",
            ))
            fig.add_trace(go.Scatter(
                x=df_h["hour"], y=df_h["orders"],
                name="Orders", yaxis="y2",
                line=dict(color="#ff4757", width=2, dash="dot"),
                mode="lines+markers",
            ))
            fig.update_layout(
                height=300,
                yaxis=dict(title="GMV (₹)"),
                yaxis2=dict(title="Orders", overlaying="y", side="right"),
                legend=dict(orientation="h", y=1.1),
                margin=dict(l=0, r=0, t=10, b=0),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)
            best = max(hourly, key=lambda x: x["gmv"])
            st.success(f"💡 Best sales hour: **{best['hour']}** — ₹{best['gmv']:,.0f} GMV, {best['orders']} orders")

    with sales_right:
        st.markdown('<div class="section-header">⏱️ Dwell Time Distribution</div>', unsafe_allow_html=True)
        buckets = dwell_data.get("buckets", [])
        if buckets:
            df_d = pd.DataFrame(buckets)
            colors = ["#ff4757", "#ffa502", "#2ed573", "#6C63FF"]
            fig = px.pie(
                df_d, names="range", values="count",
                color_discrete_sequence=colors,
                hole=0.55,
            )
            fig.update_traces(textposition="inside", textinfo="percent+label")
            fig.update_layout(
                height=300, margin=dict(l=0, r=0, t=10, b=0),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)

            quick = next((b["count"] for b in buckets if b["range"] == "<1 min"), 0)
            total = sum(b["count"] for b in buckets) or 1
            bounce_pct = round(quick / total * 100)
            if bounce_pct > 40:
                st.warning(f"⚡ **{bounce_pct}%** leave within 1 minute — improve entrance displays")
            else:
                st.success(f"✅ Good engagement: only {bounce_pct}% bounce")

    # ── Customer Journey Sankey ──
    st.markdown('<div class="section-header">🗺️ Customer Journey — Zone Flow</div>', unsafe_allow_html=True)
    transitions = journey_data.get("transitions", [])
    if transitions:
        zone_names = {
            "entrance_zone": "🚪 Entrance",
            "mid_floor": "🛍️ Mid Floor",
            "checkout_zone": "💳 Checkout",
        }
        # Build Sankey
        all_zones = list(set(
            [t["source"] for t in transitions] + [t["target"] for t in transitions]
        ))
        zone_to_idx = {z: i for i, z in enumerate(all_zones)}
        labels = [zone_names.get(z, z) for z in all_zones]

        fig = go.Figure(go.Sankey(
            node=dict(
                pad=15, thickness=20,
                label=labels,
                color=["#6C63FF", "#00D2FF", "#2ed573", "#ffa502"][:len(labels)],
            ),
            link=dict(
                source=[zone_to_idx[t["source"]] for t in transitions],
                target=[zone_to_idx[t["target"]] for t in transitions],
                value=[t["value"] for t in transitions],
                color=["rgba(108,99,255,0.3)"] * len(transitions),
            ),
        ))
        fig.update_layout(
            height=300, margin=dict(l=20, r=20, t=10, b=10),
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(size=13, color="#e0e0e0"),
        )
        st.plotly_chart(fig, use_container_width=True)

        zone_visits = journey_data.get("zone_visits", [])
        if zone_visits:
            cols = st.columns(len(zone_visits))
            for col, zv in zip(cols, zone_visits):
                col.metric(
                    zone_names.get(zv["zone"], zv["zone"]),
                    f"{zv['unique_visitors']} visitors",
                )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — OPERATIONS VIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    ops_left, ops_right = st.columns(2)

    # ── Staff Recommendations ──
    with ops_left:
        st.markdown('<div class="section-header">👥 Staff Recommendations</div>', unsafe_allow_html=True)

        staffing = recs_data.get("staffing", []) if recs_data else []
        if staffing:
            for rec in staffing[:5]:
                priority = rec.get("priority", "medium")
                css_class = f"rec-priority-{priority}"
                st.markdown(f"""
                <div class="rec-card {css_class}">
                    <strong>{rec.get('icon', '📋')} {rec.get('action', '')}</strong><br>
                    <small style="color: #8b8fa3;">⏰ {rec.get('time_display', '')} | {rec.get('reason', '')}</small><br>
                    <small style="color: #2ed573;">📊 Expected: {rec.get('estimated_impact', 'N/A')}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("✅ No staffing changes needed currently.")

        # Product placement
        st.markdown('<div class="section-header">📦 Product Placement</div>', unsafe_allow_html=True)
        placement = recs_data.get("product_placement", []) if recs_data else []
        if placement:
            for p in placement[:3]:
                st.markdown(f"""
                <div class="rec-card rec-priority-{p.get('priority', 'medium')}">
                    <strong>{p.get('icon', '📦')} {p.get('action', '')}</strong><br>
                    <small style="color: #8b8fa3;">{p.get('reason', '')}</small><br>
                    <small style="color: #2ed573;">📊 {p.get('expected_impact', '')}</small>
                </div>
                """, unsafe_allow_html=True)

    # ── Alerts & Queue ──
    with ops_right:
        st.markdown('<div class="section-header">🚨 Live Alerts</div>', unsafe_allow_html=True)

        # Queue alerts
        if queue_data:
            for q in queue_data:
                st.error(f"""
                🔔 **Queue Detected** at {q.get('camera', 'N/A')}
                - Queue length: **{q.get('queue_length', 0)} people**
                - Est. wait: **{q.get('estimated_wait_min', 0)} min**
                - 💡 {q.get('recommendation', '')}
                """)

        # Anomaly alerts
        anom_list = anomalies if isinstance(anomalies, list) else []
        if anom_list:
            for a in anom_list:
                sev = a.get("severity", "medium")
                icon = "🔴" if sev == "high" else "🟡"
                atype = a.get("type", "unknown").replace("_", " ").title()
                if sev == "high":
                    st.error(f"{icon} **{atype}** — {a.get('detail', '')}")
                else:
                    st.warning(f"{icon} **{atype}** — {a.get('detail', '')}")
        elif not queue_data:
            st.success("✅ No alerts — store operations are normal")

        # Checkout efficiency
        st.markdown('<div class="section-header">💳 Checkout Performance</div>', unsafe_allow_html=True)
        checkout_recs = recs_data.get("checkout", {}) if recs_data else {}
        eff_pct = checkout_recs.get("checkout_conversion_pct", 0)
        drop_pct = checkout_recs.get("drop_off_pct", 0)
        wait_est = checkout_recs.get("estimated_peak_wait_min", 0)

        eff_c1, eff_c2, eff_c3 = st.columns(3)
        eff_c1.metric("Checkout Conv.", f"{eff_pct:.0f}%")
        eff_c2.metric("Drop-off", f"{drop_pct:.0f}%")
        eff_c3.metric("Peak Wait", f"{wait_est:.0f} min")

        for rec in checkout_recs.get("recommendations", []):
            st.info(f"{rec.get('icon', '💡')} **{rec['action']}** — {rec.get('detail', '')}")

    # ── Zone Heatmap + Camera Performance ──
    heat_left, heat_right = st.columns(2)

    with heat_left:
        st.markdown('<div class="section-header">🗺️ Zone Activity Heatmap</div>', unsafe_allow_html=True)
        zones = heatmap_data.get("zones", [])
        if zones:
            df_z = pd.DataFrame(zones)
            labels = {"entrance_zone": "🚪 Entrance", "mid_floor": "🛍️ Mid Floor", "checkout_zone": "💳 Checkout"}
            df_z["label"] = df_z["zone"].map(lambda z: labels.get(z, z))
            fig = px.bar(
                df_z, x="label", y="count",
                color="count", color_continuous_scale=["#16213e", "#6C63FF"],
                text="count",
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(
                height=280, showlegend=False, coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=10, b=0),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                xaxis_title="", yaxis_title="Detections",
            )
            st.plotly_chart(fig, use_container_width=True)

    # ── Cross-Camera Re-Identification ───────────────────────────────────────
    st.markdown('<div class="section-header">🔗 Cross-Camera Re-Identification</div>', unsafe_allow_html=True)
    if reid_data and reid_data.get("available"):
        r1, r2, r3 = st.columns(3)
        r1.metric("👤 Unique People", reid_data.get("unique_people", 0),
                  help="De-duplicated across all cameras via appearance matching")
        r2.metric("🎞️ Local Tracks", reid_data.get("total_local_tracks", 0),
                  help="Raw per-camera tracks before de-duplication")
        cross = reid_data.get("cross_camera", [])
        r3.metric("🔗 Multi-Cam Matches", len(cross))

        if cross:
            st.caption("Shoppers re-identified across multiple cameras:")
            for c in cross[:6]:
                cams = " ➔ ".join(c.get("cameras", []))
                st.markdown(
                    f"<div class='rec-card rec-priority-medium'>"
                    f"<strong>Person #{c['global_id']}</strong>"
                    f"<span style='float:right;color:#00D2FF;'>{cams}</span><br>"
                    f"<small style='color:#8b8fa3;'>{c.get('appearances', 0)} appearances</small>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("No shoppers matched across cameras in this sample window.")
    else:
        st.info("Cross-camera ReID not available — run the pipeline to generate global_ids.json")

    with heat_right:
        st.markdown('<div class="section-header">📷 Per-Camera Performance</div>', unsafe_allow_html=True)
        by_cam = footfall.get("by_camera", {})
        if by_cam:
            df_cam = pd.DataFrame(list(by_cam.items()), columns=["Camera", "Entries"])
            df_cam = df_cam.sort_values("Entries", ascending=False)
            fig = px.bar(
                df_cam, x="Camera", y="Entries",
                color="Entries", color_continuous_scale=["#16213e", "#00D2FF"],
                text="Entries",
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(
                height=280, showlegend=False, coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=10, b=0),
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                xaxis_title="", yaxis_title="Entries",
            )
            st.plotly_chart(fig, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — STORE LAYOUT VIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-header">🏗️ Store Layout & Zone Heatmap</div>', unsafe_allow_html=True)
    st.caption("Visual zone activity overlay on the actual store floor plan.")

    # Store selector
    store_choice = st.radio(
        "Select Store", ["Store 1 — Brigade Road, Bangalore", "Store 2"],
        horizontal=True,
    )
    target_store_id = "ST1008" if "Store 1" in store_choice else "ST1076"
    layout_path = STORE_LAYOUT_PNG if "Store 1" in store_choice else STORE2_LAYOUT_PNG

    layout_col, info_col = st.columns([2, 1])
    
    # We will track which zone is currently clicked to highlight it
    highlighted_zone = None
    
    # ── Render info_col FIRST in code so button clicks are registered before drawing image ──
    with info_col:
        st.markdown('<div class="section-header">📊 Zone Activity</div>', unsafe_allow_html=True)
        zones_list = [z for z in heatmap_data.get("zones", []) if z.get("store_id", "ST1008") == target_store_id]
        zone_label_map = {
            "entrance_zone": "🚪 Entrance",
            "mid_floor":     "🛍️ Mid Floor",
            "checkout_zone": "💳 Checkout",
        }
        total_detections = sum(z["count"] for z in zones_list) or 1
        
        st.caption("Click any zone below to highlight it on the floor plan!")
        for z in zones_list:
            label = zone_label_map.get(z["zone"], z["zone"])
            pct   = round(z["count"] / total_detections * 100)
            
            # Use a button for the zone
            if st.button(f"🔍 {label}: {z['count']} detections ({pct}%)", key=f"btn_{z['zone']}_{target_store_id}", use_container_width=True):
                highlighted_zone = z["zone"]
                
            st.progress(pct / 100)

        st.divider()
        st.markdown('<div class="section-header">🗺️ Zone Definitions</div>', unsafe_allow_html=True)
        st.caption("Official Purplle zone_id format: PURPLLE_{CITY}_{STORE}_{ZONE}")
        official_zones = [
            {"Zone ID": "PURPLLE_BLR_1008_Z_ENTRY",      "Type": "ENTRANCE", "Revenue": "No"},
            {"Zone ID": "PURPLLE_BLR_1008_Z01",          "Type": "DISPLAY",  "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_BLR_1008_Z02",          "Type": "SHELF",    "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_BLR_1008_Z03",          "Type": "DISPLAY",  "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_BLR_1008_Z_BILLING_01", "Type": "BILLING",  "Revenue": "Yes"},
        ]
        st.table(official_zones)

    # ── Render layout_col SECOND ──
    with layout_col:
        if layout_path.exists():
            import numpy as np
            import PIL.Image as PILImage
            import PIL.ImageDraw as PILDraw

            img = PILImage.open(layout_path)
            img_w, img_h = img.size

            # Build heatmap overlay from zone activity
            zones_data = [z for z in heatmap_data.get("zones", []) if z.get("store_id", "ST1008") == target_store_id]
            
            overlay = PILImage.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
            draw = PILDraw.Draw(overlay)
            
            # Approximate bounding boxes for detailed zones (relative x0, y0, x1, y1)
            zone_bboxes = {
                # Store 1
                "Main Entrance": (0.0, 0.4, 0.15, 0.8),
                "Exit Area": (0.0, 0.0, 0.15, 0.4),
                "Left Shelf": (0.1, 0.0, 0.5, 0.2),
                "Skincare Aisle": (0.5, 0.0, 0.85, 0.2),
                "Entry Display": (0.25, 0.4, 0.45, 0.6),
                "Center Display": (0.45, 0.4, 0.65, 0.6),
                "Right Aisle": (0.1, 0.8, 0.5, 1.0),
                "Lipstick Aisle": (0.5, 0.8, 0.85, 1.0),
                "Billing Counter Queue": (0.8, 0.3, 0.95, 0.7),
                
                # Store 2
                "Side Entrance": (0.5, 0.85, 0.7, 1.0),
            }

            # Draw highlight if a zone was clicked
            if highlighted_zone:
                bbox = zone_bboxes.get(highlighted_zone)
                if bbox:
                    x0, y0, x1, y1 = bbox
                    px0, py0 = x0 * img_w, y0 * img_h
                    px1, py1 = x1 * img_w, y1 * img_h
                    
                    # Draw a glowing highlight box
                    draw.rectangle([px0, py0, px1, py1], fill=(255, 193, 7, 120), outline=(255, 193, 7, 255), width=4)
            
            # For detailed zones, we don't draw massive blocks to avoid covering the floorplan.
            # They will be listed cleanly in the Zone Activity sidebar.

            # Composite
            base = img.convert("RGBA")
            composite = PILImage.alpha_composite(base, overlay)
            st.image(composite, caption=f"{store_choice} — Zone Activity Heatmap (Click a zone to highlight)",
                     use_container_width=True)
        else:
            st.warning(f"Layout PNG not found: {layout_path}")
            st.info("Copy layout PNGs to data/layouts/ to enable this view.")

    with info_col:
        st.markdown('<div class="section-header">📊 Zone Activity</div>', unsafe_allow_html=True)
        zones_list = [z for z in heatmap_data.get("zones", []) if z.get("store_id", "ST1008") == target_store_id]
        zone_label_map = {
            "entrance_zone": "🚪 Entrance",
            "mid_floor":     "🛍️ Mid Floor",
            "checkout_zone": "💳 Checkout",
        }
        total_detections = sum(z["count"] for z in zones_list) or 1
        for z in zones_list:
            label = zone_label_map.get(z["zone"], z["zone"])
            pct   = round(z["count"] / total_detections * 100)
            st.markdown(f"**{label}**: {z['count']} detections ({pct}%)")
            st.progress(pct / 100)

        st.divider()
        st.markdown('<div class="section-header">🗺️ Zone Definitions</div>', unsafe_allow_html=True)
        st.caption("Official Purplle zone_id format: PURPLLE_{CITY}_{STORE}_{ZONE}")
        official_zones = [
            {"Zone ID": "PURPLLE_BLR_1008_Z_ENTRY",      "Type": "ENTRANCE", "Revenue": "No"},
            {"Zone ID": "PURPLLE_BLR_1008_Z01",           "Type": "DISPLAY",  "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_BLR_1008_Z02",           "Type": "SHELF",    "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_BLR_1008_Z03",           "Type": "DISPLAY",  "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_BLR_1008_Z_BILLING_01",  "Type": "BILLING",  "Revenue": "Yes"},
        ] if "Store 1" in store_choice else [
            {"Zone ID": "PURPLLE_MUM_1076_Z_ENTRY",       "Type": "ENTRANCE", "Revenue": "No"},
            {"Zone ID": "PURPLLE_MUM_1076_Z01",           "Type": "SHELF",    "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_MUM_1076_Z02",           "Type": "DISPLAY",  "Revenue": "Yes"},
            {"Zone ID": "PURPLLE_MUM_1076_Z_BILLING_01",  "Type": "BILLING",  "Revenue": "Yes"},
        ]
        st.dataframe(pd.DataFrame(official_zones), hide_index=True, use_container_width=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — AI INSIGHTS VIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    ai_left, ai_right = st.columns([2, 1])

    with ai_left:
        st.markdown('<div class="section-header">🧠 AI Store Intelligence Report</div>', unsafe_allow_html=True)
        st.caption("Auto-generated analysis powered by OpenAI GPT — combining CCTV analytics + POS data")

        if st.button("🔍 Generate AI Report", type="primary", use_container_width=True):
            with st.spinner("🤖 Analyzing store data with AI..."):
                report = None
                try:
                    r = requests.get(f"{API_BASE}/report", timeout=30)
                    r.raise_for_status()
                    report = r.json().get("data", {})
                except Exception as e:
                    st.error(f"Report generation failed: {e}")

                if report:
                    narrative = report.get("narrative", "")
                    st.markdown(f'<div class="ai-report">{narrative}</div>', unsafe_allow_html=True)

                    # Store health from report
                    hs = report.get("health_score", {})
                    if hs:
                        breakdown = hs.get("breakdown", {})
                        st.markdown("#### Health Score Breakdown")
                        hc1, hc2, hc3, hc4 = st.columns(4)
                        hc1.metric("🚶 Traffic", f"{breakdown.get('traffic', 0)}/25")
                        hc2.metric("📈 Conversion", f"{breakdown.get('conversion', 0)}/25")
                        hc3.metric("🛡️ Safety", f"{breakdown.get('safety', 0)}/25")
                        hc4.metric("💎 Engagement", f"{breakdown.get('engagement', 0)}/25")
        else:
            st.info("Click 'Generate AI Report' to create a comprehensive store intelligence report.")

    with ai_right:
        st.markdown('<div class="section-header">📈 Predictions</div>', unsafe_allow_html=True)

        if predictions:
            nxt = predictions.get("next_hour_footfall", {})
            peak = predictions.get("peak_analysis", {})
            conv_trend = predictions.get("conversion_trend", {})

            if nxt.get("predicted_footfall") is not None:
                st.metric("Next Hour Footfall", nxt["predicted_footfall"],
                          help=f"Confidence: {nxt.get('confidence_pct', 0)}%")
                trend = nxt.get("trend", "stable")
                trend_icon = "📈" if trend == "increasing" else "📉" if trend == "decreasing" else "➡️"
                st.caption(f"{trend_icon} Trend: **{trend}** ({nxt.get('trend_rate', 0):+.1f}/hour)")

            if peak.get("peak_hour"):
                st.metric("Today's Peak Hour", peak["peak_hour"])
                st.caption(f"🏔️ {peak.get('peak_count', 0)} visitors")
                if peak.get("weekend_projected_peak"):
                    st.metric("Weekend Projection", f"{peak['weekend_projected_peak']} visitors",
                              help="Estimated +30% over weekday traffic")

            if conv_trend.get("trend"):
                trend = conv_trend["trend"]
                if trend == "insufficient_data":
                    st.metric("Conversion Trend", "➡️ Insufficient Data", help="Need at least 2 hours of data to establish a trend")
                elif trend == "no_sales_data":
                    st.metric("Conversion Trend", "➡️ No Sales Data", help="No valid sales data matched the current footfall")
                else:
                    t_icon = "📈" if trend == "improving" else "📉" if trend == "declining" else "➡️"
                    st.metric("Conversion Trend", f"{t_icon} {trend.title()}")
                    if conv_trend.get("predicted_next_hour_rate"):
                        st.caption(f"Next hour est: {conv_trend['predicted_next_hour_rate']:.1f}%")
        else:
            st.info("No predictions available.")

        # Store Health Breakdown
        st.divider()
        st.markdown('<div class="section-header">🏥 Health Breakdown</div>', unsafe_allow_html=True)
        if health_data and health_data.get("breakdown"):
            bd = health_data["breakdown"]
            for metric, score in bd.items():
                pct = int(score / 25 * 100)
                color = "#2ed573" if pct >= 70 else "#ffa502" if pct >= 40 else "#ff4757"
                st.markdown(f"""
                **{metric.title()}**: {score}/25
                """)
                st.progress(pct / 100)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — ASK YOUR STORE (Conversational Analytics)
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-header">💬 Ask Your Store — AI-Powered Q&A</div>', unsafe_allow_html=True)
    st.caption("Ask any question about your store's performance. Powered by OpenAI GPT + real-time analytics.")

    # Suggested questions
    st.markdown("**📌 Suggested questions:**")
    suggestions = [
        "Why were sales low in the morning?",
        "Which zone attracts the most customers?",
        "What time should I deploy more staff?",
        "How is our conversion rate compared to industry?",
        "Give me a summary of today's performance.",
    ]

    # Create buttons for suggestions
    scols = st.columns(len(suggestions))
    selected_q = None
    for i, (col, q) in enumerate(zip(scols, suggestions)):
        if col.button(q[:25] + "...", key=f"sq_{i}", use_container_width=True):
            selected_q = q

    st.divider()

    # Chat input
    question = st.text_input(
        "Ask anything...",
        value=selected_q or "",
        placeholder="e.g., Why is conversion dropping? What's our busiest zone?",
        key="store_question",
    )

    if question and st.button("🚀 Ask", type="primary", use_container_width=True):
        # Show user message
        st.markdown(f'<div class="chat-user">{question}</div>', unsafe_allow_html=True)

        with st.spinner("🤖 Thinking..."):
            result = post_api("ask", {"question": question})

        if result:
            answer = result.get("answer", "No response received.")
            st.markdown(f'<div class="chat-ai">{answer}</div>', unsafe_allow_html=True)
            st.caption(f"📡 Model: {result.get('model', 'N/A')} | Sources: {', '.join(result.get('data_sources', []))}")
        else:
            st.error("Failed to get a response. Check your OPENAI_API_KEY.")

    # Quick metrics context
    with st.expander("📊 Raw Data Context (for verification)"):
        col_a, col_b = st.columns(2)
        with col_a:
            st.json({
                "footfall": footfall.get("total_footfall"),
                "buyers": conversion.get("total_buyers"),
                "conversion_rate": conversion.get("conversion_rate_pct"),
                "gmv": f"₹{conversion.get('total_gmv', 0):,.0f}",
                "peak_occupancy": occupancy.get("peak_occupancy"),
                "bounce_rate": bounce_data.get("bounce_rate_pct"),
            })
        with col_b:
            st.json({
                "revenue_per_visitor": f"₹{rpv_data.get('revenue_per_visitor', 0):,.0f}",
                "checkout_efficiency": checkout_eff.get("checkout_efficiency_pct"),
                "top_zone": (heatmap_data.get("zones") or [{}])[0].get("zone"),
                "anomalies": len(anomalies) if isinstance(anomalies, list) else 0,
                "cameras": footfall.get("by_camera"),
                "health_score": health_data.get("overall_score"),
            })


# ── Auto-refresh ──────────────────────────────────────────────────────────────
time.sleep(refresh)
st.rerun()