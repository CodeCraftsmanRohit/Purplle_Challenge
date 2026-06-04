"""
Generate a professional 10-slide PDF pitch deck for Purplle Tech Challenge 2026.
Run: python generate_pitch_deck.py
Output: PitchDeck_Purplle2026.pdf
"""
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import KeepTogether
import os

# ── Paths ───────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(BASE, "SnapShots")
OUT  = os.path.join(BASE, "PitchDeck_Purplle2026.pdf")

def img(name, width=18*cm, height=None):
    path = os.path.join(SNAP, name)
    if not os.path.exists(path):
        return Spacer(1, 1*cm)
    i = Image(path)
    aspect = i.imageHeight / float(i.imageWidth)
    i.drawWidth  = width
    i.drawHeight = height if height else width * aspect
    return i

# ── Color Palette ──────────────────────────────────────────────────────────
PURPLE      = colors.HexColor("#6B21A8")   # deep violet
CLAY        = colors.HexColor("#CC785C")   # clay accent
SAGE        = colors.HexColor("#6B7F62")   # sage green
WHITE       = colors.white
LIGHT_BG    = colors.HexColor("#FAF9F5")
INK         = colors.HexColor("#1A1915")
MUTED       = colors.HexColor("#6E6A60")
DIVIDER     = colors.HexColor("#E5E0D4")

# ── Styles ──────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

COVER_TITLE = S("cover_title",
    fontSize=36, leading=44, textColor=WHITE,
    fontName="Helvetica-Bold", alignment=TA_CENTER)
COVER_SUB = S("cover_sub",
    fontSize=16, leading=24, textColor=colors.HexColor("#E8D5F5"),
    fontName="Helvetica", alignment=TA_CENTER)
COVER_FOOTER = S("cover_footer",
    fontSize=10, leading=14, textColor=colors.HexColor("#C4A8D8"),
    fontName="Helvetica", alignment=TA_CENTER)

SLIDE_TITLE = S("slide_title",
    fontSize=24, leading=30, textColor=PURPLE,
    fontName="Helvetica-Bold", alignment=TA_LEFT,
    spaceAfter=6)
SLIDE_BODY = S("slide_body",
    fontSize=12, leading=18, textColor=INK,
    fontName="Helvetica", alignment=TA_LEFT,
    spaceAfter=4)
SLIDE_BULLET = S("slide_bullet",
    fontSize=11, leading=17, textColor=INK,
    fontName="Helvetica", alignment=TA_LEFT,
    leftIndent=14, spaceAfter=3,
    bulletIndent=4)
SLIDE_LABEL = S("slide_label",
    fontSize=10, leading=14, textColor=MUTED,
    fontName="Helvetica", alignment=TA_LEFT)
PILLAR_TITLE = S("pillar_title",
    fontSize=12, leading=16, textColor=PURPLE,
    fontName="Helvetica-Bold", alignment=TA_CENTER)
PILLAR_BODY = S("pillar_body",
    fontSize=10, leading=14, textColor=INK,
    fontName="Helvetica", alignment=TA_CENTER)
CAPTION = S("caption",
    fontSize=9, leading=12, textColor=MUTED,
    fontName="Helvetica-Oblique", alignment=TA_CENTER)
SLIDE_NUM = S("slide_num",
    fontSize=9, leading=12, textColor=MUTED,
    fontName="Helvetica", alignment=TA_RIGHT)
METRIC_BIG = S("metric_big",
    fontSize=28, leading=34, textColor=PURPLE,
    fontName="Helvetica-Bold", alignment=TA_CENTER)
METRIC_LABEL = S("metric_label",
    fontSize=10, leading=14, textColor=MUTED,
    fontName="Helvetica", alignment=TA_CENTER)
ROADMAP_TITLE = S("roadmap_title",
    fontSize=12, leading=16, textColor=WHITE,
    fontName="Helvetica-Bold", alignment=TA_CENTER)
ROADMAP_BODY = S("roadmap_body",
    fontSize=10, leading=14, textColor=colors.HexColor("#E8D5F5"),
    fontName="Helvetica", alignment=TA_CENTER)

# ── Helper ──────────────────────────────────────────────────────────────────
def divider():
    return HRFlowable(width="100%", thickness=1.5, color=DIVIDER, spaceAfter=8, spaceBefore=4)

def tag(text, bg=PURPLE, fg=WHITE):
    return Paragraph(
        f'<font color="#{bg.hexval()[2:]}">{text}</font>',
        S("tag", fontSize=9, fontName="Helvetica-Bold",
          textColor=fg, backColor=bg,
          borderPadding=(3,8,3,8), leading=14, alignment=TA_CENTER)
    )

def slide_header(num, title):
    return [
        Table([[
            Paragraph(title, SLIDE_TITLE),
            Paragraph(f"Slide {num} / 10", SLIDE_NUM),
        ]], colWidths=[21*cm, 3*cm],
            style=TableStyle([
                ("VALIGN", (0,0), (-1,-1), "BOTTOM"),
                ("TOPPADDING", (0,0), (-1,-1), 0),
                ("BOTTOMPADDING", (0,0), (-1,-1), 0),
            ])
        ),
        divider(),
    ]

def colored_box(content_rows, bg=PURPLE, radius=8):
    """Wrap content in a colored rounded box."""
    t = Table(content_rows, colWidths=[22*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), bg),
        ("ROUNDEDCORNERS", [radius]),
        ("TOPPADDING",  (0,0), (-1,-1), 14),
        ("BOTTOMPADDING", (0,0), (-1,-1), 14),
        ("LEFTPADDING", (0,0), (-1,-1), 20),
        ("RIGHTPADDING", (0,0), (-1,-1), 20),
    ]))
    return t

# ══════════════════════════════════════════════════════════════════════════════
# Build slides
# ══════════════════════════════════════════════════════════════════════════════
story = []
W, H = landscape(A4)

# ── SLIDE 1: Cover ─────────────────────────────────────────────────────────
cover_table = Table([[
    Paragraph("🏪 Store Intelligence System", COVER_TITLE),
    Spacer(1, 0.4*cm),
    Paragraph("AI-Powered Multi-Store Analytics", COVER_SUB),
    Paragraph("CCTV  ·  POS Data  ·  Generative AI  ·  Computer Vision", COVER_SUB),
    Spacer(1, 1*cm),
    Paragraph("Purplle Tech Challenge 2026  ·  Round 2  ·  Rohit Kumar", COVER_FOOTER),
    Spacer(1, 0.3*cm),
    Paragraph("Brigade Road, Bangalore  &  Mumbai  ·  9 Cameras  ·  2 Stores", COVER_FOOTER),
]], colWidths=[W - 4*cm])
cover_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), PURPLE),
    ("TOPPADDING",    (0,0), (-1,-1), 3*cm),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3*cm),
    ("LEFTPADDING",   (0,0), (-1,-1), 2*cm),
    ("RIGHTPADDING",  (0,0), (-1,-1), 2*cm),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
]))
story.append(cover_table)
story.append(PageBreak())

# ── SLIDE 2: The Problem ────────────────────────────────────────────────────
story.extend(slide_header(2, "The Problem — Retail CCTV is 'Dark Data'"))
story.append(Paragraph(
    "Currently, CCTV footage is used <b>strictly for security</b>. Store managers have <b>zero visibility</b> "
    "into the physical customer journey. Billions of rupees in revenue are lost annually due to this blind spot.",
    SLIDE_BODY))
story.append(Spacer(1, 0.3*cm))

problems = [
    ("❌  Invisible Funnels", "Cannot track physical conversion: Entrance → Browse → Purchase"),
    ("❌  No Dwell Analytics", "No way to measure zone-specific dwell times or bounce rates"),
    ("❌  No Queue Alerts", "No automated detection when billing queues form and customers leave"),
    ("❌  Disconnected Data", "Multi-store CCTV is completely disconnected from POS sales data"),
]
for title, body in problems:
    t = Table([[
        Paragraph(f"<b>{title}</b>", S("pt", fontSize=12, fontName="Helvetica-Bold",
                  textColor=WHITE, alignment=TA_LEFT)),
        Paragraph(body, S("pb", fontSize=11, fontName="Helvetica",
                  textColor=colors.HexColor("#F5E8FF"), alignment=TA_LEFT)),
    ]], colWidths=[8*cm, 14*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), PURPLE),
        ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING", (0,0), (-1,-1), 12), ("RIGHTPADDING", (0,0), (-1,-1), 12),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.2*cm))
story.append(PageBreak())

# ── SLIDE 3: Our Solution ───────────────────────────────────────────────────
story.extend(slide_header(3, "Our Solution — From Video Feeds to Business Intelligence"))
story.append(Paragraph(
    "We built an end-to-end platform that <b>extracts physical customer behavior</b> from cameras "
    "and <b>merges it with POS data</b> to generate real-time, actionable business intelligence.",
    SLIDE_BODY))
story.append(Spacer(1, 0.4*cm))

pillars = [
    (PURPLE,  "🎥\nVision\nPipeline",
     "YOLOv8n + ByteTrack\nPerson Detection &\nMulti-Object Tracking\nacross 9 camera feeds\n(2 stores)"),
    (CLAY,    "📊\nAnalytics\nEngine",
     "19 FastAPI Endpoints\nConversion Funnels,\nDwell Heatmaps,\nQueue Alerts &\nStaff Recommendations"),
    (SAGE,    "🤖\nGenerative\nAI",
     "OpenAI GPT-4o-mini\nHealth Score Reports,\n'Ask Your Store'\nNatural Language\nQ&A Chatbot"),
]
pillar_cells = []
for bg, title, body in pillars:
    cell = Table([
        [Paragraph(title, S("pt", fontSize=14, fontName="Helvetica-Bold",
                            textColor=WHITE, alignment=TA_CENTER, leading=18))],
        [Spacer(1, 0.2*cm)],
        [Paragraph(body, S("pb", fontSize=10, fontName="Helvetica",
                           textColor=WHITE, alignment=TA_CENTER, leading=14))],
    ], colWidths=[7*cm])
    cell.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("TOPPADDING", (0,0), (-1,-1), 20), ("BOTTOMPADDING", (0,0), (-1,-1), 20),
        ("LEFTPADDING", (0,0), (-1,-1), 10), ("RIGHTPADDING", (0,0), (-1,-1), 10),
        ("ALIGN", (0,0), (-1,-1), "CENTER"), ("VALIGN", (0,0), (-1,-1), "TOP"),
    ]))
    pillar_cells.append(cell)

pillars_row = Table([pillar_cells], colWidths=[7.5*cm, 7.5*cm, 7.5*cm])
pillars_row.setStyle(TableStyle([
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("LEFTPADDING", (0,0), (-1,-1), 3), ("RIGHTPADDING", (0,0), (-1,-1), 3),
]))
story.append(pillars_row)
story.append(PageBreak())

# ── SLIDE 4: Architecture ───────────────────────────────────────────────────
story.extend(slide_header(4, "System Architecture — Modular & Production-Ready"))
story.append(Paragraph(
    "100% modular design. Raw vision processing, business logic, and frontend visualization are "
    "cleanly separated into independent, testable layers.",
    SLIDE_BODY))
story.append(Spacer(1, 0.2*cm))

arch_data = [
    ["📥 Data Sources", "⚙️ Vision Pipeline", "📊 Analytics", "🌐 FastAPI", "📺 Dashboard"],
    [
        "Store 1 (BLR)\n5 cameras\n\nStore 2 (MUM)\n4 cameras\n\nPOS Sales CSV",
        "YOLOv8n\nPerson Detection\n↓\nByteTrack\nTracking\n↓\nZone Polygons\nOfficial IDs",
        "metrics_engine\nFootfall · Funnel\n↓\npredictive.py\nForecasts\n↓\nai_insights.py\nGPT Reports",
        "19 REST\nEndpoints\n\n/metrics\n/funnel\n/reid\n/ask\n/predict",
        "Streamlit\n5 Tabs\n\nExecutive\nOperations\nStore Layout\nAI Insights\nAsk Your Store",
    ]
]
arch_table = Table(arch_data, colWidths=[4.3*cm]*5)
arch_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), PURPLE),
    ("TEXTCOLOR",  (0,0), (-1,0), WHITE),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,0), 11),
    ("BACKGROUND", (0,1), (0,1), colors.HexColor("#EDE9FE")),
    ("BACKGROUND", (1,1), (1,1), colors.HexColor("#FFF3EE")),
    ("BACKGROUND", (2,1), (2,1), colors.HexColor("#EEF4EC")),
    ("BACKGROUND", (3,1), (3,1), colors.HexColor("#EDE9FE")),
    ("BACKGROUND", (4,1), (4,1), colors.HexColor("#FFF3EE")),
    ("FONTSIZE",   (0,1), (-1,1), 9),
    ("FONTNAME",   (0,1), (-1,1), "Helvetica"),
    ("TEXTCOLOR",  (0,1), (-1,1), INK),
    ("ALIGN",      (0,0), (-1,-1), "CENTER"),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 10), ("BOTTOMPADDING", (0,0), (-1,-1), 10),
    ("GRID",       (0,0), (-1,-1), 0.5, DIVIDER),
    ("ROWBACKGROUNDS", (0,0), (-1,-1), [None, None]),
]))
story.append(arch_table)
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph("→ CCTV feeds → YOLOv8 → ByteTrack → Zone Events → Analytics Engine → 19 APIs → Live Dashboard", CAPTION))
story.append(PageBreak())

# ── SLIDE 5: Event Schema ───────────────────────────────────────────────────
story.extend(slide_header(5, "Official Event Schema Compliance"))
story.append(Paragraph(
    "Fully compliant with Purplle's official <b>JSONL schema</b>. "
    "113 events generated across 2 stores using the <b>PURPLLE_{CITY}_{STORE}_{ZONE}</b> zone ID format.",
    SLIDE_BODY))
story.append(Spacer(1, 0.2*cm))

schema_data = [
    ["event_type", "id_token", "store_code / store_id", "camera_id", "is_staff", "zone_id"],
    ["entry", "ID_10005", "store_1008", "CAM_2", "false", "—"],
    ["exit", "ID_10005", "store_1008", "CAM_2", "false", "—"],
    ["zone_entered", "ID_10003", "ST1008", "CAM_3", "false", "PURPLLE_BLR_1008_Z06"],
    ["zone_exited",  "ID_10003", "ST1008", "CAM_3", "false", "PURPLLE_BLR_1008_Z06"],
    ["queue_completed", "ID_00042", "ST1008", "CAM_4", "false", "PURPLLE_BLR_1008_Z_BILLING_01"],
    ["queue_abandoned", "ID_00099", "ST1008", "CAM_4", "false", "PURPLLE_BLR_1008_Z_BILLING_01"],
]
schema_table = Table(schema_data, colWidths=[3.5*cm, 2.8*cm, 4.5*cm, 2.8*cm, 2*cm, 6.8*cm])
schema_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), PURPLE),
    ("TEXTCOLOR",  (0,0), (-1,0), WHITE),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 9),
    ("FONTNAME",   (0,1), (-1,-1), "Helvetica"),
    ("TEXTCOLOR",  (0,1), (-1,-1), INK),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#F5F0FF"), WHITE]),
    ("ALIGN",      (0,0), (-1,-1), "CENTER"),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7),
    ("GRID",       (0,0), (-1,-1), 0.5, DIVIDER),
]))
story.append(schema_table)
story.append(Spacer(1, 0.3*cm))
story.append(Paragraph(
    "✅  Staff auto-excluded via 10-min dwell heuristic  ·  ✅  30-sec re-entry cooldown deduplication  ·  ✅  113 total events validated",
    CAPTION))
story.append(PageBreak())

# ── SLIDE 6: Live Dashboard ─────────────────────────────────────────────────
story.extend(slide_header(6, "Live Dashboard — Real-Time Executive View"))
story.append(Paragraph(
    "Auto-refreshing metrics giving store managers instant insight into Occupancy, "
    "Conversion Funnel, Hourly Sales, and Customer Journey.",
    SLIDE_BODY))
story.append(Spacer(1, 0.2*cm))
row = Table([[
    img("Store_Occupancy_Over_Time.png", width=10*cm),
    img("Customer_Conversion_Funnel.png", width=10*cm),
]], colWidths=[11*cm, 11*cm])
row.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"), ("VALIGN", (0,0), (-1,-1), "TOP")]))
story.append(row)
story.append(Spacer(1, 0.2*cm))
row2 = Table([[
    img("Hourly_Sales_BreakDown.png", width=10*cm),
    img("Popular_Times.png", width=10*cm),
]], colWidths=[11*cm, 11*cm])
row2.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"), ("VALIGN", (0,0), (-1,-1), "TOP")]))
story.append(row2)
story.append(PageBreak())

# ── SLIDE 7: Store Layout ───────────────────────────────────────────────────
story.extend(slide_header(7, "Physical-to-Digital Mapping — Store Layout & Zone Heatmap"))
story.append(Paragraph(
    "Raw bounding box pixel coordinates are mapped to <b>official PURPLLE zone polygons</b> "
    "and overlaid on actual store blueprints. Clickable zones let managers see exactly where traffic concentrates.",
    SLIDE_BODY))
story.append(Spacer(1, 0.15*cm))
row = Table([[
    img("Store1_WITH_YELLOW_HIGHLIGHT_BOX.png", width=10.5*cm),
    img("Store2_WITH_YELLOW_HIGHLIGHT_BOX.png", width=10.5*cm),
]], colWidths=[11.5*cm, 11.5*cm])
row.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"), ("VALIGN", (0,0), (-1,-1), "TOP"),
                          ("LEFTPADDING", (0,0), (-1,-1), 2), ("RIGHTPADDING", (0,0), (-1,-1), 2)]))
story.append(row)
story.append(Spacer(1, 0.2*cm))
story.append(Paragraph(
    "Left: Store 1 — Brigade Road, Bangalore (ST1008) · Right: Store 2 — Mumbai (ST1076)",
    CAPTION))
story.append(PageBreak())

# ── SLIDE 8: Generative AI ──────────────────────────────────────────────────
story.extend(slide_header(8, "Generative AI — Health Reports & 'Ask Your Store'"))
story.append(Paragraph(
    "OpenAI GPT-4o-mini is embedded directly into the analytics layer. Live metrics are "
    "injected as <b>structured JSON</b> (not prose) to eliminate hallucinations completely.",
    SLIDE_BODY))
story.append(Spacer(1, 0.15*cm))
row = Table([[
    img("AI_Insights.png", width=10.5*cm),
    img("AskYourStore_Chatbot.png", width=10.5*cm),
]], colWidths=[11.5*cm, 11.5*cm])
row.setStyle(TableStyle([("ALIGN", (0,0), (-1,-1), "CENTER"), ("VALIGN", (0,0), (-1,-1), "TOP"),
                          ("LEFTPADDING", (0,0), (-1,-1), 2), ("RIGHTPADDING", (0,0), (-1,-1), 2)]))
story.append(row)
story.append(Spacer(1, 0.2*cm))
bullets_row = Table([[
    Paragraph("✅  <b>Zero Hallucination</b> — metrics injected as structured JSON into GPT system prompt", SLIDE_BULLET),
    Paragraph("✅  <b>Actionable Advice</b> — auto-generates staffing, product placement & anomaly recommendations", SLIDE_BULLET),
]], colWidths=[11*cm, 11*cm])
story.append(bullets_row)
story.append(PageBreak())

# ── SLIDE 9: Results & Tech Stack ───────────────────────────────────────────
story.extend(slide_header(9, "Results & Tech Stack — What We Delivered"))
story.append(Spacer(1, 0.2*cm))

metrics = [
    ("297",  "Unique Visitors\nTracked"),
    ("113",  "JSONL Events\nGenerated"),
    ("9",    "Cameras\nProcessed"),
    ("2",    "Stores\n(BLR + MUM)"),
    ("19",   "FastAPI\nEndpoints"),
    ("73",   "Cross-Camera\nReID Matches"),
]
metric_cells = []
for val, label in metrics:
    cell = Table([
        [Paragraph(val, METRIC_BIG)],
        [Paragraph(label, METRIC_LABEL)],
    ], colWidths=[3.8*cm])
    cell.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#F5F0FF")),
        ("TOPPADDING", (0,0), (-1,-1), 12), ("BOTTOMPADDING", (0,0), (-1,-1), 12),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ]))
    metric_cells.append(cell)

metrics_table = Table([metric_cells], colWidths=[3.9*cm]*6)
metrics_table.setStyle(TableStyle([
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("LEFTPADDING", (0,0), (-1,-1), 2), ("RIGHTPADDING", (0,0), (-1,-1), 2),
]))
story.append(metrics_table)
story.append(Spacer(1, 0.4*cm))

stack_data = [
    ["Detection", "Tracking", "Analytics", "Generative AI", "API", "Dashboard", "Deployment"],
    ["YOLOv8n\nultralytics", "ByteTrack\nReID", "Pandas\nSciPy\nNumPy", "OpenAI\nGPT-4o-mini", "FastAPI\nv3.0", "Streamlit\nPlotly", "Docker\nCompose"],
]
stack_table = Table(stack_data, colWidths=[3.3*cm]*7)
stack_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), PURPLE),
    ("TEXTCOLOR",  (0,0), (-1,0), WHITE),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 9),
    ("FONTNAME",   (0,1), (-1,-1), "Helvetica"),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#F5F0FF"), WHITE]),
    ("ALIGN",      (0,0), (-1,-1), "CENTER"),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
    ("GRID",       (0,0), (-1,-1), 0.5, DIVIDER),
]))
story.append(stack_table)
story.append(PageBreak())

# ── SLIDE 10: Future Roadmap ─────────────────────────────────────────────────
story.extend(slide_header(10, "Future Roadmap — Path to Production"))
story.append(Paragraph(
    "The current system is a batch-processing proof of concept. These 4 steps would take it to a "
    "full production retail AI platform:",
    SLIDE_BODY))
story.append(Spacer(1, 0.4*cm))

roadmap = [
    (PURPLE, "🔴  Phase 1\nLive Streaming",
     "Replace static MP4 processing with real-time RTSP\nWebSocket camera streams via OpenCV + GStreamer"),
    (CLAY,   "🟠  Phase 2\nGPU Acceleration",
     "Deploy TensorRT-optimised YOLOv8 for real-time\nedge inference on in-store NVIDIA Jetson hardware"),
    (SAGE,   "🟢  Phase 3\nDeep ReID Embeddings",
     "Upgrade from spatial-temporal ReID to OSNet\nappearance embeddings for higher multi-cam accuracy"),
    (colors.HexColor("#1D4ED8"), "🔵  Phase 4\nKafka + Data Lake",
     "Stream events.jsonl to Apache Kafka topics,\nflowing into a regional Purplle analytics data lake"),
]
for bg, title, body in roadmap:
    t = Table([[
        Paragraph(title, S("rt", fontSize=13, fontName="Helvetica-Bold",
                           textColor=WHITE, alignment=TA_LEFT, leading=18)),
        Paragraph(body,  S("rb", fontSize=11, fontName="Helvetica",
                           textColor=WHITE, alignment=TA_LEFT, leading=16)),
    ]], colWidths=[6*cm, 16*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("TOPPADDING", (0,0), (-1,-1), 12), ("BOTTOMPADDING", (0,0), (-1,-1), 12),
        ("LEFTPADDING", (0,0), (-1,-1), 16), ("RIGHTPADDING", (0,0), (-1,-1), 16),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.25*cm))

# ── Build PDF ────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    OUT,
    pagesize=landscape(A4),
    rightMargin=1*cm, leftMargin=1*cm,
    topMargin=1*cm, bottomMargin=1*cm,
)
doc.build(story)
print(f"\n✅  PDF generated: {OUT}\n")
