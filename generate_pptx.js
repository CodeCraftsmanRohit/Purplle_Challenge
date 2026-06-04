/**
 * generate_pptx.js — 10-Slide Pitch Deck for Purplle Tech Challenge 2026
 * Run: node generate_pptx.js
 * Output: PurplleStoreIntelligence.pptx
 */
const PptxGenJS = require("pptxgenjs");
const path = require("path");

// ── Design System ──────────────────────────────────────────────────────
const C = {
  DARK:   "0D0D1A",
  LIGHT:  "F8F7FF",
  PURPLE: "7C3AED",
  SOFT:   "A78BFA",
  GREEN:  "10B981",
  AMBER:  "F59E0B",
  TEXT:   "1A1A2E",
  MUTED:  "6B7280",
  WHITE:  "FFFFFF",
  BORDER: "E5E7EB",
  ROW_ALT:"F3F0FF",
  CARD_BG:"1E1E3A",
  ACCENT_LIGHT: "EDE9FE",
};

const FONT_TITLE = "Trebuchet MS";
const FONT_BODY  = "Calibri";

// Factory: fresh shadow each time
function cardShadow() {
  return { type:"outer", blur:8, offset:3, angle:135, color:"000000", opacity:0.08 };
}

function cardOpts(x, y, w, h, extra={}) {
  return {
    x, y, w, h,
    fill:{ color:C.WHITE },
    line:{ color:C.BORDER, width:1 },
    shadow: cardShadow(),
    rectRadius: 0.1,
    ...extra
  };
}

// ── Init ────────────────────────────────────────────────────────────────
const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_16x9";
pptx.author = "Rohit Kumar";
pptx.company = "Purplle Tech Challenge 2026";
pptx.subject = "Store Intelligence System";

// ════════════════════════════════════════════════════════════════════════
// SLIDE 1 — COVER
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.DARK };

  // Badge chips
  const badges = ["Computer Vision", "Generative AI", "Retail Analytics"];
  badges.forEach((label, i) => {
    s.addText(label, {
      x: 0.6, y: 0.5 + i * 0.42,
      w: 2.0, h: 0.32,
      fontSize: 9, fontFace: FONT_BODY, bold: true,
      color: C.WHITE,
      fill: { color: C.PURPLE },
      align: "center", valign: "middle",
      rectRadius: 0.15,
    });
  });

  // Title
  s.addText("Store Intelligence\nSystem", {
    x: 0.5, y: 2.0, w: 5.5, h: 1.6,
    fontSize: 40, fontFace: FONT_TITLE, bold: true,
    color: C.WHITE, lineSpacingMultiple: 0.9,
  });

  // Subtitle
  s.addText("AI-Powered Multi-Store Analytics\nCCTV  ·  POS Data  ·  Generative AI", {
    x: 0.5, y: 3.6, w: 5.5, h: 0.8,
    fontSize: 14, fontFace: FONT_BODY,
    color: C.SOFT, lineSpacingMultiple: 1.2,
  });

  // Footer
  s.addText("Purplle Tech Challenge 2026  ·  Rohit Kumar", {
    x: 0.5, y: 4.85, w: 5, h: 0.35,
    fontSize: 10, fontFace: FONT_BODY,
    color: C.MUTED,
  });

  // Right side: 3×3 camera grid
  const camLabels = ["CAM_1","CAM_2","CAM_3","CAM_4","CAM_5","CAM_6","CAM_7","CAM_8","CAM_9"];
  for (let row = 0; row < 3; row++) {
    for (let col = 0; col < 3; col++) {
      const idx = row * 3 + col;
      const isAlt = (row + col) % 2 === 0;
      const cx = 6.5 + col * 1.15;
      const cy = 0.6 + row * 1.55;

      s.addShape(pptx.ShapeType.roundRect, {
        x: cx, y: cy, w: 1.05, h: 1.4,
        fill: { color: isAlt ? C.PURPLE : C.CARD_BG, transparency: isAlt ? 85 : 0 },
        line: { color: C.PURPLE, width: 0.5, transparency: 50 },
        rectRadius: 0.08,
      });

      // Camera label
      s.addText(camLabels[idx], {
        x: cx, y: cy + 1.05, w: 1.05, h: 0.3,
        fontSize: 7, fontFace: FONT_BODY, bold: true,
        color: C.SOFT, align: "center",
      });

      // Fake scan lines in cam
      s.addShape(pptx.ShapeType.rect, {
        x: cx + 0.08, y: cy + 0.15, w: 0.89, h: 0.02,
        fill: { color: C.SOFT, transparency: 80 },
        line: { width: 0 },
      });
      s.addShape(pptx.ShapeType.rect, {
        x: cx + 0.08, y: cy + 0.5, w: 0.89, h: 0.02,
        fill: { color: C.SOFT, transparency: 80 },
        line: { width: 0 },
      });
    }
  }
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 2 — THE PROBLEM
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("Retail CCTV is 'Dark Data'", {
    x: 0.5, y: 0.3, w: 8, h: 0.6,
    fontSize: 32, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  // Left: 4 problem cards
  const problems = [
    ["Invisible Funnels", "Cannot track physical conversion: Entrance → Browse → Purchase"],
    ["No Dwell Analytics", "No way to measure zone-specific dwell times or bounce rates"],
    ["No Queue Alerts", "No automated detection when billing queues form and customers leave"],
    ["Disconnected Data", "Multi-store CCTV completely disconnected from POS sales systems"],
  ];

  problems.forEach(([title, desc], i) => {
    const cy = 1.1 + i * 1.05;

    // White card background
    s.addShape(pptx.ShapeType.roundRect, cardOpts(0.5, cy, 5.8, 0.9));

    // Purple accent bar (left edge)
    s.addShape(pptx.ShapeType.rect, {
      x: 0.55, y: cy + 0.08, w: 0.06, h: 0.74,
      fill: { color: C.PURPLE }, line: { width: 0 },
    });

    // Title
    s.addText(title, {
      x: 0.8, y: cy + 0.05, w: 5.2, h: 0.35,
      fontSize: 14, fontFace: FONT_BODY, bold: true, color: C.TEXT,
    });

    // Description
    s.addText(desc, {
      x: 0.8, y: cy + 0.4, w: 5.2, h: 0.4,
      fontSize: 11, fontFace: FONT_BODY, color: C.MUTED,
    });
  });

  // Right: dark card with stat
  s.addShape(pptx.ShapeType.roundRect, {
    x: 6.6, y: 1.1, w: 3.1, h: 4.1,
    fill: { color: C.TEXT }, rectRadius: 0.12,
    shadow: cardShadow(),
    line: { width: 0 },
  });

  s.addText("₹ Billions", {
    x: 6.6, y: 1.4, w: 3.1, h: 0.9,
    fontSize: 42, fontFace: FONT_TITLE, bold: true,
    color: C.PURPLE, align: "center",
  });
  s.addText("lost to dark data\nannually", {
    x: 6.6, y: 2.3, w: 3.1, h: 0.6,
    fontSize: 13, fontFace: FONT_BODY, color: C.MUTED, align: "center",
  });

  // Progress bars (empty = showing the gap)
  const barLabels = ["Conversion Visibility", "Dwell Measurement", "Queue Alerts"];
  barLabels.forEach((label, i) => {
    const by = 3.2 + i * 0.55;
    s.addText(label, {
      x: 7.0, y: by, w: 2.4, h: 0.22,
      fontSize: 9, fontFace: FONT_BODY, color: C.MUTED,
    });
    // Empty bar bg
    s.addShape(pptx.ShapeType.roundRect, {
      x: 7.0, y: by + 0.22, w: 2.3, h: 0.15,
      fill: { color: C.DARK, transparency: 50 }, line: { width: 0 }, rectRadius: 0.07,
    });
    // Tiny fill to show "almost nothing"
    s.addShape(pptx.ShapeType.roundRect, {
      x: 7.0, y: by + 0.22, w: 0.25, h: 0.15,
      fill: { color: C.AMBER }, line: { width: 0 }, rectRadius: 0.07,
    });
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 3 — SOLUTION
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("From Video Feeds to Business Intelligence", {
    x: 0.5, y: 0.3, w: 9, h: 0.6,
    fontSize: 28, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  s.addText("We built an end-to-end platform that extracts physical customer behavior from cameras and merges it with POS data.", {
    x: 0.5, y: 0.9, w: 9, h: 0.4,
    fontSize: 12, fontFace: FONT_BODY, color: C.MUTED,
  });

  const pillars = [
    { icon: "🎥", title: "Vision\nPipeline", stat: "9 Camera Feeds",
      body: "YOLOv8n + ByteTrack\nmulti-object tracking\nacross 2 stores", color: C.PURPLE },
    { icon: "📊", title: "Analytics\nEngine", stat: "19 FastAPI Endpoints",
      body: "Conversion funnels,\ndwell heatmaps, queue\nalerts & recommendations", color: "CC785C" },
    { icon: "🤖", title: "Generative\nAI", stat: "GPT-4o-mini",
      body: "Health reports + NLQ\nchatbot. Zero hallucination\nvia structured JSON", color: "6B7F62" },
  ];

  pillars.forEach((p, i) => {
    const px = 0.5 + i * 3.15;
    const pw = 2.95;

    // Card bg
    s.addShape(pptx.ShapeType.roundRect, cardOpts(px, 1.5, pw, 3.7));

    // Top accent strip
    s.addShape(pptx.ShapeType.rect, {
      x: px, y: 1.5, w: pw, h: 0.08,
      fill: { color: p.color }, line: { width: 0 },
    });

    // Icon circle
    s.addShape(pptx.ShapeType.ellipse, {
      x: px + pw/2 - 0.4, y: 1.8, w: 0.8, h: 0.8,
      fill: { color: p.color, transparency: 85 },
      line: { color: p.color, width: 1.5 },
    });
    s.addText(p.icon, {
      x: px + pw/2 - 0.4, y: 1.82, w: 0.8, h: 0.8,
      fontSize: 24, align: "center", valign: "middle",
    });

    // Title
    s.addText(p.title, {
      x: px + 0.2, y: 2.75, w: pw - 0.4, h: 0.6,
      fontSize: 16, fontFace: FONT_TITLE, bold: true,
      color: C.TEXT, align: "center", lineSpacingMultiple: 0.9,
    });

    // Stat badge
    s.addText(p.stat, {
      x: px + 0.3, y: 3.4, w: pw - 0.6, h: 0.35,
      fontSize: 12, fontFace: FONT_BODY, bold: true,
      color: C.WHITE, align: "center", valign: "middle",
      fill: { color: p.color }, rectRadius: 0.15,
    });

    // Body
    s.addText(p.body, {
      x: px + 0.3, y: 3.9, w: pw - 0.6, h: 1.1,
      fontSize: 11, fontFace: FONT_BODY, color: C.MUTED,
      align: "center", lineSpacingMultiple: 1.3,
    });
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 4 — ARCHITECTURE
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("System Architecture — 100% Modular", {
    x: 0.5, y: 0.3, w: 9, h: 0.6,
    fontSize: 28, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  const stages = [
    { title: "DATA\nSOURCES", body: "BLR 5 Cameras\nMUM 4 Cameras\nPOS Sales CSV", bg: C.TEXT },
    { title: "VISION\nPIPELINE", body: "YOLOv8n\nByteTrack\nZone Polygons", bg: C.PURPLE },
    { title: "ANALYTICS\nENGINE", body: "metrics_engine\npredictive.py\nai_insights.py", bg: C.TEXT },
    { title: "FastAPI\nv3.0", body: "19 Endpoints\n/metrics /funnel\n/reid /ask /predict", bg: C.PURPLE },
    { title: "STREAMLIT\nDASHBOARD", body: "5 Tabs\nExecutive · Ops\nLayout · AI · Chat", bg: C.TEXT },
  ];

  stages.forEach((st, i) => {
    const sx = 0.3 + i * 1.95;
    const sw = 1.7;

    // Stage box
    s.addShape(pptx.ShapeType.roundRect, {
      x: sx, y: 1.3, w: sw, h: 2.8,
      fill: { color: st.bg }, line: { width: 0 },
      rectRadius: 0.1, shadow: cardShadow(),
    });

    // Stage title
    s.addText(st.title, {
      x: sx + 0.05, y: 1.45, w: sw - 0.1, h: 0.7,
      fontSize: 12, fontFace: FONT_TITLE, bold: true,
      color: C.WHITE, align: "center", lineSpacingMultiple: 0.9,
    });

    // Accent line under title
    s.addShape(pptx.ShapeType.rect, {
      x: sx + 0.25, y: 2.2, w: sw - 0.5, h: 0.03,
      fill: { color: C.SOFT }, line: { width: 0 },
    });

    // Stage body
    s.addText(st.body, {
      x: sx + 0.1, y: 2.35, w: sw - 0.2, h: 1.5,
      fontSize: 10, fontFace: FONT_BODY,
      color: C.SOFT, align: "center", lineSpacingMultiple: 1.3,
    });

    // Arrow between stages
    if (i < stages.length - 1) {
      s.addShape(pptx.ShapeType.triangle, {
        x: sx + sw + 0.02, y: 2.5, w: 0.2, h: 0.25,
        fill: { color: C.PURPLE }, line: { width: 0 },
        rotate: 90,
      });
    }
  });

  // Caption
  s.addText("CCTV feeds → YOLOv8 → ByteTrack → Zone Events → Analytics → 19 APIs → Live Dashboard", {
    x: 0.5, y: 4.4, w: 9, h: 0.35,
    fontSize: 10, fontFace: FONT_BODY, italic: true,
    color: C.MUTED, align: "center",
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 5 — EVENT SCHEMA
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("Flawless Data Pipeline — Official Schema Compliant", {
    x: 0.5, y: 0.3, w: 9, h: 0.6,
    fontSize: 26, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  // Schema table
  const tableRows = [
    [
      { text:"Event Type", options:{ bold:true, fontSize:9, color:C.WHITE, fill:{ color:C.PURPLE } }},
      { text:"ID Token", options:{ bold:true, fontSize:9, color:C.WHITE, fill:{ color:C.PURPLE } }},
      { text:"Store Code", options:{ bold:true, fontSize:9, color:C.WHITE, fill:{ color:C.PURPLE } }},
      { text:"Camera", options:{ bold:true, fontSize:9, color:C.WHITE, fill:{ color:C.PURPLE } }},
      { text:"Staff?", options:{ bold:true, fontSize:9, color:C.WHITE, fill:{ color:C.PURPLE } }},
      { text:"Zone ID", options:{ bold:true, fontSize:9, color:C.WHITE, fill:{ color:C.PURPLE } }},
    ],
    ...([
      ["entry","ID_10005","store_1008","CAM_2","false","—"],
      ["exit","ID_10005","store_1008","CAM_2","false","—"],
      ["zone_entered","ID_10003","ST1008","CAM_3","false","PURPLLE_BLR_1008_Z06"],
      ["zone_exited","ID_10003","ST1008","CAM_3","false","PURPLLE_BLR_1008_Z06"],
      ["queue_completed","ID_00042","ST1008","CAM_4","false","PURPLLE_BLR_1008_Z_BILLING_01"],
      ["queue_abandoned","ID_00099","ST1008","CAM_4","false","PURPLLE_BLR_1008_Z_BILLING_01"],
    ].map((row, ri) => row.map(cell => ({
      text: cell,
      options: { fontSize:8, fontFace:"Courier New", color:C.TEXT, fill:{ color: ri%2===0 ? C.ROW_ALT : C.WHITE } }
    })))),
  ];

  s.addTable(tableRows, {
    x: 0.4, y: 1.1, w: 6.3,
    colW: [1.2, 0.9, 0.9, 0.7, 0.55, 2.05],
    border: { type:"solid", pt:0.5, color:C.BORDER },
    rowH: [0.35, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3],
    fontFace: FONT_BODY,
    autoPage: false,
  });

  // Right: validation badges
  const validations = [
    { text:"113 Events\nValidated", icon:"✅" },
    { text:"Staff Auto-Excluded\n(10-min heuristic)", icon:"🛡️" },
    { text:"30s Re-entry\nDeduplication", icon:"🔄" },
  ];

  validations.forEach((v, i) => {
    const vy = 1.2 + i * 1.2;
    s.addShape(pptx.ShapeType.roundRect, cardOpts(7.0, vy, 2.7, 1.0));

    // Green accent
    s.addShape(pptx.ShapeType.rect, {
      x: 7.05, y: vy + 0.12, w: 0.06, h: 0.76,
      fill: { color: C.GREEN }, line: { width: 0 },
    });

    s.addText(v.icon, {
      x: 7.2, y: vy + 0.1, w: 0.5, h: 0.5,
      fontSize: 20, align: "center",
    });

    s.addText(v.text, {
      x: 7.7, y: vy + 0.15, w: 1.9, h: 0.7,
      fontSize: 11, fontFace: FONT_BODY, bold: true,
      color: C.TEXT, lineSpacingMultiple: 1.1,
    });
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 6 — DASHBOARD
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("Real-Time Executive Dashboard", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 28, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  // Top-Left: Line chart — Occupancy
  s.addShape(pptx.ShapeType.roundRect, cardOpts(0.4, 0.85, 4.4, 2.2));
  s.addText("📈 Live Store Occupancy", {
    x: 0.55, y: 0.9, w: 4, h: 0.3,
    fontSize: 11, fontFace: FONT_BODY, bold: true, color: C.TEXT,
  });
  s.addChart(pptx.ChartType.line, [{
    name: "Occupancy",
    labels: ["0s","5s","10s","15s","20s","25s","30s"],
    values: [1, 2, 4, 3, 5, 8, 6],
  }], {
    x: 0.55, y: 1.2, w: 4.1, h: 1.7,
    chartColors: [C.SOFT],
    lineSmooth: true,
    lineSize: 2.5,
    showLegend: false,
    showTitle: false,
    catAxisLabelFontSize: 8,
    valAxisLabelFontSize: 8,
    catAxisLabelColor: C.MUTED,
    valAxisLabelColor: C.MUTED,
    plotArea: { fill:{ color:C.WHITE } },
  });

  // Top-Right: Funnel (manual bars)
  s.addShape(pptx.ShapeType.roundRect, cardOpts(5.2, 0.85, 4.4, 2.2));
  s.addText("🔄 Customer Conversion Funnel", {
    x: 5.35, y: 0.9, w: 4, h: 0.3,
    fontSize: 11, fontFace: FONT_BODY, bold: true, color: C.TEXT,
  });

  const funnel = [
    { label:"Entered Store", val:297, pct:"100%", w:3.8, color:C.PURPLE },
    { label:"Browsed", val:101, pct:"34%", w:2.6, color:C.SOFT },
    { label:"Reached Checkout", val:13, pct:"4%", w:0.9, color:"A78BFA" },
    { label:"Purchased", val:13, pct:"4%", w:0.9, color:C.GREEN },
  ];
  funnel.forEach((f, i) => {
    const fy = 1.3 + i * 0.4;
    const barX = 5.5 + (3.8 - f.w) / 2;
    s.addShape(pptx.ShapeType.roundRect, {
      x: barX, y: fy, w: f.w, h: 0.28,
      fill: { color: f.color }, line: { width: 0 }, rectRadius: 0.04,
    });
    s.addText(`${f.label}  ${f.val} (${f.pct})`, {
      x: 5.5, y: fy, w: 3.8, h: 0.28,
      fontSize: 8, fontFace: FONT_BODY, bold: true,
      color: C.WHITE, align: "center", valign: "middle",
    });
  });

  // Bottom-Left: Bar chart — GMV
  s.addShape(pptx.ShapeType.roundRect, cardOpts(0.4, 3.2, 4.4, 2.2));
  s.addText("💰 Hourly GMV (₹)", {
    x: 0.55, y: 3.25, w: 4, h: 0.3,
    fontSize: 11, fontFace: FONT_BODY, bold: true, color: C.TEXT,
  });
  s.addChart(pptx.ChartType.bar, [{
    name: "GMV",
    labels: ["12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00"],
    values: [10000, 2000, 4000, 2500, 6000, 2800, 3500, 10200, 500],
  }], {
    x: 0.55, y: 3.5, w: 4.1, h: 1.75,
    chartColors: [C.PURPLE],
    showLegend: false, showTitle: false,
    catAxisLabelFontSize: 7, valAxisLabelFontSize: 7,
    catAxisLabelColor: C.MUTED, valAxisLabelColor: C.MUTED,
    plotArea: { fill:{ color:C.WHITE } },
    barGapWidthPct: 80,
  });

  // Bottom-Right: Bar chart — Footfall
  s.addShape(pptx.ShapeType.roundRect, cardOpts(5.2, 3.2, 4.4, 2.2));
  s.addText("👣 Hourly Footfall (Popular Times)", {
    x: 5.35, y: 3.25, w: 4, h: 0.3,
    fontSize: 11, fontFace: FONT_BODY, bold: true, color: C.TEXT,
  });
  s.addChart(pptx.ChartType.bar, [{
    name: "Footfall",
    labels: ["12:00","13:00","14:00","15:00","16:00","17:00","18:00","19:00","20:00"],
    values: [8, 3, 5, 4, 7, 5, 6, 3, 2],
  }], {
    x: 5.35, y: 3.5, w: 4.1, h: 1.75,
    chartColors: [C.SOFT],
    showLegend: false, showTitle: false,
    catAxisLabelFontSize: 7, valAxisLabelFontSize: 7,
    catAxisLabelColor: C.MUTED, valAxisLabelColor: C.MUTED,
    plotArea: { fill:{ color:C.WHITE } },
    barGapWidthPct: 80,
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 7 — STORE LAYOUT
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("Physical-to-Digital Zone Mapping", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 28, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  s.addText("Mapping camera bounding-box pixel coordinates to official PURPLLE zone polygons, overlaid on actual store blueprints.", {
    x: 0.5, y: 0.75, w: 9, h: 0.3,
    fontSize: 10, fontFace: FONT_BODY, color: C.MUTED,
  });

  // ST1008 — Bangalore
  s.addShape(pptx.ShapeType.roundRect, cardOpts(0.3, 1.15, 4.6, 3.6));
  s.addText("ST1008 — Brigade Road, Bangalore", {
    x: 0.3, y: 1.15, w: 4.6, h: 0.35,
    fontSize: 10, fontFace: FONT_BODY, bold: true,
    color: C.WHITE, align: "center", valign: "middle",
    fill: { color: C.PURPLE },
  });

  const blrZones = [
    { name:"Left Shelf", pct:29, x:0.5, y:1.65, w:2.0, h:0.7, trans:20 },
    { name:"Skincare Aisle", pct:21, x:2.6, y:1.65, w:2.0, h:0.7, trans:35 },
    { name:"Right Aisle", pct:19, x:0.5, y:2.45, w:2.0, h:0.65, trans:45 },
    { name:"Lipstick Aisle", pct:11, x:2.6, y:2.45, w:2.0, h:0.65, trans:60 },
    { name:"Entry Display", pct:9, x:0.5, y:3.2, w:1.4, h:0.5, trans:70 },
    { name:"Exit Area", pct:9, x:2.0, y:3.2, w:1.2, h:0.5, trans:70 },
    { name:"Main Entrance", pct:6, x:3.3, y:3.2, w:1.4, h:0.5, trans:0, color:C.BORDER },
    { name:"FOH / BOH", pct:0, x:0.5, y:3.8, w:4.2, h:0.8, trans:0, color:"F3F4F6" },
  ];

  blrZones.forEach(z => {
    s.addShape(pptx.ShapeType.roundRect, {
      x: z.x, y: z.y, w: z.w, h: z.h,
      fill: { color: z.color || C.PURPLE, transparency: z.trans },
      line: { color: C.PURPLE, width: 0.5, transparency: 40 },
      rectRadius: 0.04,
    });
    s.addText(`${z.name}\n${z.pct}%`, {
      x: z.x, y: z.y, w: z.w, h: z.h,
      fontSize: 8, fontFace: FONT_BODY, bold: true,
      color: z.trans < 50 ? C.WHITE : C.TEXT,
      align: "center", valign: "middle", lineSpacingMultiple: 1.1,
    });
  });

  // ST1076 — Mumbai
  s.addShape(pptx.ShapeType.roundRect, cardOpts(5.1, 1.15, 4.6, 3.6));
  s.addText("ST1076 — Mumbai", {
    x: 5.1, y: 1.15, w: 4.6, h: 0.35,
    fontSize: 10, fontFace: FONT_BODY, bold: true,
    color: C.WHITE, align: "center", valign: "middle",
    fill: { color: "CC785C" },
  });

  const mumZones = [
    { name:"Side Entrance", pct:54, x:5.3, y:1.65, w:4.2, h:1.1, trans:10 },
    { name:"Main Entrance", pct:43, x:5.3, y:2.85, w:4.2, h:1.0, trans:25 },
    { name:"Right Aisle", pct:4, x:5.3, y:3.95, w:4.2, h:0.65, trans:80 },
  ];

  mumZones.forEach(z => {
    s.addShape(pptx.ShapeType.roundRect, {
      x: z.x, y: z.y, w: z.w, h: z.h,
      fill: { color: C.PURPLE, transparency: z.trans },
      line: { color: C.PURPLE, width: 0.5, transparency: 40 },
      rectRadius: 0.04,
    });
    s.addText(`${z.name}\n${z.pct}%`, {
      x: z.x, y: z.y, w: z.w, h: z.h,
      fontSize: 9, fontFace: FONT_BODY, bold: true,
      color: z.trans < 50 ? C.WHITE : C.TEXT,
      align: "center", valign: "middle",
    });
  });

  // Heatmap legend
  const legendColors = [
    { label:"High", color:C.PURPLE, trans:10 },
    { label:"Medium", color:C.PURPLE, trans:45 },
    { label:"Low", color:C.PURPLE, trans:75 },
    { label:"Empty", color:C.BORDER, trans:0 },
  ];
  legendColors.forEach((l, i) => {
    const lx = 3.0 + i * 1.3;
    s.addShape(pptx.ShapeType.rect, {
      x: lx, y: 4.95, w: 0.3, h: 0.2,
      fill: { color: l.color, transparency: l.trans },
      line: { color: C.BORDER, width: 0.5 },
    });
    s.addText(l.label, {
      x: lx + 0.35, y: 4.93, w: 0.8, h: 0.25,
      fontSize: 8, fontFace: FONT_BODY, color: C.MUTED,
    });
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 8 — GENERATIVE AI
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText('"Ask Your Store" & AI Health Reports', {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 26, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  // LEFT: AI Health Report
  s.addShape(pptx.ShapeType.roundRect, cardOpts(0.3, 0.9, 4.6, 4.4));

  // Purple header bar
  s.addShape(pptx.ShapeType.rect, {
    x: 0.3, y: 0.9, w: 4.6, h: 0.35,
    fill: { color: C.PURPLE }, line: { width: 0 },
  });
  s.addText("🤖 AI Store Intelligence Report", {
    x: 0.4, y: 0.9, w: 4.4, h: 0.35,
    fontSize: 10, fontFace: FONT_BODY, bold: true,
    color: C.WHITE, valign: "middle",
  });

  // Score boxes
  const scores = [
    { label:"Traffic", score:"25/25", color:C.GREEN },
    { label:"Conversion", score:"25/25", color:C.GREEN },
    { label:"Safety", score:"20/25", color:C.AMBER },
    { label:"Engagement", score:"0/25", color:"EF4444" },
  ];
  scores.forEach((sc, i) => {
    const bx = 0.45 + i * 1.1;
    s.addShape(pptx.ShapeType.roundRect, {
      x: bx, y: 1.4, w: 1.0, h: 0.65,
      fill: { color: C.WHITE },
      line: { color: sc.color, width: 1.5 },
      rectRadius: 0.06,
    });
    s.addText(sc.score, {
      x: bx, y: 1.4, w: 1.0, h: 0.4,
      fontSize: 14, fontFace: FONT_TITLE, bold: true,
      color: sc.color, align: "center",
    });
    s.addText(sc.label, {
      x: bx, y: 1.78, w: 1.0, h: 0.25,
      fontSize: 8, fontFace: FONT_BODY,
      color: C.MUTED, align: "center",
    });
  });

  // Report sections
  const sections = [
    "Key Observations",
    "Immediate Action Items",
    "Staffing Recommendations",
    "Predicted Peak Tomorrow: 10:00 AM · 12 visitors",
  ];
  sections.forEach((sec, i) => {
    const sy = 2.2 + i * 0.5;
    s.addShape(pptx.ShapeType.rect, {
      x: 0.5, y: sy, w: 4.2, h: 0.4,
      fill: { color: i % 2 === 0 ? C.ROW_ALT : C.WHITE },
      line: { width: 0 },
    });
    s.addText(sec, {
      x: 0.6, y: sy + 0.02, w: 4.0, h: 0.36,
      fontSize: 9, fontFace: FONT_BODY, bold: i < 3,
      color: C.TEXT, valign: "middle",
    });
  });

  // Green badges
  const aiBadges = ["Zero Hallucination Architecture", "Structured JSON Injection"];
  aiBadges.forEach((b, i) => {
    s.addText(`✅  ${b}`, {
      x: 0.5 + i * 2.3, y: 4.5, w: 2.2, h: 0.3,
      fontSize: 8, fontFace: FONT_BODY, bold: true,
      color: C.GREEN,
      fill: { color: C.WHITE },
      line: { color: C.GREEN, width: 0.5 },
      rectRadius: 0.12,
      align: "center", valign: "middle",
    });
  });

  // RIGHT: Chat UI
  s.addShape(pptx.ShapeType.roundRect, cardOpts(5.1, 0.9, 4.6, 4.4));

  // Dark header
  s.addShape(pptx.ShapeType.rect, {
    x: 5.1, y: 0.9, w: 4.6, h: 0.35,
    fill: { color: C.TEXT }, line: { width: 0 },
  });
  s.addText("💬 Ask Your Store — AI-Powered Q&A", {
    x: 5.2, y: 0.9, w: 4.4, h: 0.35,
    fontSize: 10, fontFace: FONT_BODY, bold: true,
    color: C.WHITE, valign: "middle",
  });

  // Question bubble
  s.addShape(pptx.ShapeType.roundRect, {
    x: 6.0, y: 1.5, w: 3.5, h: 0.5,
    fill: { color: C.PURPLE }, line: { width: 0 }, rectRadius: 0.2,
  });
  s.addText("Why were sales low in the morning?", {
    x: 6.1, y: 1.5, w: 3.3, h: 0.5,
    fontSize: 10, fontFace: FONT_BODY, bold: true,
    color: C.WHITE, align: "center", valign: "middle",
  });

  // Answer bubble
  s.addShape(pptx.ShapeType.roundRect, {
    x: 5.3, y: 2.2, w: 4.2, h: 1.6,
    fill: { color: C.WHITE },
    line: { color: C.BORDER, width: 1 },
    rectRadius: 0.15, shadow: cardShadow(),
  });
  s.addText(
    "With 297 visitors and 101 browsers, your 34% browse rate indicates decent engagement, " +
    "but morning hours (12:00–14:00) showed significantly lower traffic.\n\n" +
    "Actionable: Improve signage visibility · Staff peak zones · Add morning promotions",
    {
      x: 5.45, y: 2.3, w: 3.9, h: 1.4,
      fontSize: 9, fontFace: FONT_BODY, color: C.TEXT,
      lineSpacingMultiple: 1.3,
    }
  );

  // Suggested question chips
  const chips = [
    "Which zone attracts most?",
    "When should I deploy staff?",
    "Give today's summary",
    "Predict next hour traffic",
  ];
  chips.forEach((chip, i) => {
    const cx = 5.3 + (i % 2) * 2.25;
    const cy = 4.0 + Math.floor(i / 2) * 0.42;
    s.addText(chip, {
      x: cx, y: cy, w: 2.15, h: 0.32,
      fontSize: 7.5, fontFace: FONT_BODY,
      color: C.PURPLE,
      fill: { color: C.ROW_ALT },
      rectRadius: 0.12,
      align: "center", valign: "middle",
    });
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 9 — RESULTS & TECH STACK
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.LIGHT };

  s.addText("What We Delivered", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 32, fontFace: FONT_TITLE, bold: true, color: C.TEXT,
  });

  // 6 stat cards (2 rows × 3 cols)
  const stats = [
    ["297", "Unique Visitors"],
    ["113", "JSONL Events"],
    ["9", "Cameras Processed"],
    ["2", "Stores (BLR+MUM)"],
    ["19", "FastAPI Endpoints"],
    ["73", "Cross-Camera ReID"],
  ];

  stats.forEach((st, i) => {
    const col = i % 3;
    const row = Math.floor(i / 3);
    const sx = 0.5 + col * 3.1;
    const sy = 0.9 + row * 1.5;

    s.addShape(pptx.ShapeType.roundRect, cardOpts(sx, sy, 2.85, 1.3));

    s.addText(st[0], {
      x: sx, y: sy + 0.1, w: 2.85, h: 0.7,
      fontSize: 36, fontFace: FONT_TITLE, bold: true,
      color: C.PURPLE, align: "center",
    });
    s.addText(st[1], {
      x: sx, y: sy + 0.8, w: 2.85, h: 0.35,
      fontSize: 11, fontFace: FONT_BODY,
      color: C.MUTED, align: "center",
    });
  });

  // Tech stack chips
  s.addText("Tech Stack", {
    x: 0.5, y: 4.0, w: 2, h: 0.35,
    fontSize: 13, fontFace: FONT_BODY, bold: true, color: C.TEXT,
  });

  const techs = ["YOLOv8n", "ByteTrack", "Pandas / SciPy", "OpenAI GPT-4o-mini", "FastAPI v3.0", "Streamlit", "Docker"];
  techs.forEach((tech, i) => {
    s.addText(tech, {
      x: 0.5 + i * 1.35, y: 4.4, w: 1.25, h: 0.35,
      fontSize: 8, fontFace: FONT_BODY, bold: true,
      color: C.WHITE,
      fill: { color: C.TEXT },
      rectRadius: 0.15,
      align: "center", valign: "middle",
    });
  });
}

// ════════════════════════════════════════════════════════════════════════
// SLIDE 10 — ROADMAP
// ════════════════════════════════════════════════════════════════════════
{
  const s = pptx.addSlide();
  s.background = { fill: C.DARK };

  s.addText("Path to Production", {
    x: 0.5, y: 0.25, w: 9, h: 0.6,
    fontSize: 32, fontFace: FONT_TITLE, bold: true, color: C.WHITE,
  });
  s.addText("Current: batch-processing proof-of-concept → Target: full retail AI platform", {
    x: 0.5, y: 0.85, w: 9, h: 0.3,
    fontSize: 11, fontFace: FONT_BODY, color: C.MUTED,
  });

  const phases = [
    { title:"Phase 1: Live Streaming", body:"Replace static MP4 with real-time RTSP/WebSocket camera streams via OpenCV + GStreamer" },
    { title:"Phase 2: GPU Acceleration", body:"TensorRT-optimized YOLOv8 on NVIDIA Jetson edge hardware for real-time inference" },
    { title:"Phase 3: Deep ReID", body:"OSNet appearance embeddings replacing spatial-temporal ReID for higher multi-cam accuracy" },
    { title:"Phase 4: Kafka + Data Lake", body:"Stream events.jsonl to Apache Kafka → Purplle regional analytics data lake" },
  ];

  phases.forEach((p, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const px = 0.4 + col * 4.8;
    const py = 1.3 + row * 1.7;

    // Card bg
    s.addShape(pptx.ShapeType.roundRect, {
      x: px, y: py, w: 4.5, h: 1.5,
      fill: { color: C.CARD_BG }, line: { width: 0 },
      rectRadius: 0.1, shadow: cardShadow(),
    });

    // Purple accent bar
    s.addShape(pptx.ShapeType.rect, {
      x: px + 0.05, y: py + 0.15, w: 0.06, h: 1.2,
      fill: { color: C.PURPLE }, line: { width: 0 },
    });

    // Title
    s.addText(p.title, {
      x: px + 0.25, y: py + 0.15, w: 4.0, h: 0.4,
      fontSize: 14, fontFace: FONT_TITLE, bold: true,
      color: C.WHITE,
    });

    // Body
    s.addText(p.body, {
      x: px + 0.25, y: py + 0.6, w: 4.0, h: 0.75,
      fontSize: 11, fontFace: FONT_BODY,
      color: C.SOFT, lineSpacingMultiple: 1.3,
    });
  });

  // Bottom badge
  s.addText("Built for Purplle Tech Challenge 2026", {
    x: 2.5, y: 4.85, w: 5, h: 0.4,
    fontSize: 11, fontFace: FONT_BODY, bold: true,
    color: C.WHITE,
    fill: { color: C.PURPLE },
    rectRadius: 0.18,
    align: "center", valign: "middle",
  });
}

// ── Save ────────────────────────────────────────────────────────────────
const outPath = path.join(__dirname, "PurplleStoreIntelligence.pptx");
pptx.writeFile({ fileName: outPath })
  .then(() => { console.log("PPTX generated:", outPath); })
  .catch(err => { console.error("Error:", err); process.exit(1); });
