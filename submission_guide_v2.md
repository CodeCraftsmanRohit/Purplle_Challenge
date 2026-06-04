# 🏆 Final Submission Guide — Purplle Tech Challenge 2026

> **Status:** Ready for final submission. Follow every step in order.

---

## ✅ Pre-Flight Checklist (Do This First)

Before touching the HackerEarth portal, verify each item:

```powershell
# Run from: d:\purple-feat-all-improvements\purple-feat-all-improvements

# 1. Confirm events.jsonl exists and has content
Get-Content data\events\events.jsonl | Measure-Object -Line   # should be 113+ lines

# 2. Run all tests
.\venv\Scripts\pytest tests\ -v

# 3. Confirm API starts clean
.\venv\Scripts\uvicorn api.main:app --host 0.0.0.0 --port 8000

# 4. Confirm dashboard loads
.\venv\Scripts\streamlit run dashboard/app.py
```

| Item | File | Status |
|---|---|---|
| Event log (JSONL) | `data/events/events.jsonl` | ✅ 113 events, schema validated |
| README | `README.md` | ✅ Includes architecture diagram |
| Design doc | `DESIGN.md` + `docs/DESIGN.md` | ✅ Includes **AI-Assisted Decisions** section |
| Engineering choices | `CHOICES.md` + `docs/CHOICES.md` | ✅ Includes Schema + API Architecture sections |
| API tests | `tests/test_api.py` | ✅ Run `pytest tests/ -v` to confirm |

---

## 📝 Step 1: Title

Go to the HackerEarth form. Paste this into the **Title** field:

```
Store Intelligence System — AI-Powered Multi-Store Analytics from CCTV + POS + Generative AI
```

---

## 📄 Step 2: Description

Paste the following **exactly** into the Description field (the portal renders markdown):

```markdown
## 🚀 Store Intelligence System

An enterprise-grade, end-to-end AI analytics platform that transforms raw CCTV footage from **two retail stores** (Brigade Road, Bangalore + Mumbai) and Point-of-Sale data into real-time business intelligence — powered by Computer Vision and Generative AI.

---

### 🌟 The Problem We Solved
Retail CCTV footage is "dark data" — used only for security, never for business insight. Store managers have no visibility into physical conversion funnels, dwell times, queue friction, or cross-store performance comparisons.

### 💡 Our Solution
We ingest multi-store CCTV feeds concurrently through a YOLOv8 + ByteTrack vision pipeline, map customer coordinates to physical zone polygons (using Purplle's official `PURPLLE_{CITY}_{STORE}_{ZONE}` format), and merge the spatial data with POS sales records. An embedded **OpenAI GPT-4o-mini** analyst interprets this data to generate dynamic health reports and answer natural language queries.

---

### 🔑 Key Capabilities

**Vision & Tracking**
- YOLOv8n + ByteTrack detects and tracks every customer across 9 camera feeds
- Staff automatically excluded via 10-minute dwell heuristic (`is_staff: true` in events)
- Cross-camera Re-Identification deduplicates the same person across cameras

**Event Schema (Official Purplle Format)**
- Emits: `entry`, `exit`, `zone_entered`, `zone_exited`, `queue_completed`, `queue_abandoned`
- All events include: `id_token`, `store_code`, `camera_id`, `is_staff`, `zone_id` (official format)

**Business Analytics (19 API Endpoints)**
- 4-Stage Conversion Funnel: Entrance → Browsed → Checkout → Purchased
- Bounce Rate, Dwell Time Distribution, Revenue Per Visitor
- Customer Journey Sankey Diagram, Queue Formation Detection
- Store Health Score (0–100 composite across Traffic, Conversion, Safety, Engagement)

**Generative AI**
- `/report`: Auto-generates an executive summary using live metrics as structured context
- `/ask`: "Ask Your Store" chatbot — managers ask questions in plain English and get data-backed answers
- Anti-hallucination guardrails: all metrics injected as JSON, not prose

**Predictive Analytics**
- SciPy `linregress` for next-hour footfall forecasting and conversion trend analysis
- Peak hour identification, weekend traffic projection

---

### 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Detection | YOLOv8n (ultralytics) |
| Tracking | ByteTrack |
| Analytics | pandas, scipy, numpy |
| Generative AI | OpenAI GPT-4o-mini |
| API | FastAPI (19 REST endpoints) |
| Dashboard | Streamlit + Plotly + PIL |
| Deployment | Docker Compose |
| Testing | pytest |
```

---

## 🎨 Step 3: Theme

Select the option that best matches **"AI/ML"** or **"Computer Vision"** or **"Retail Analytics"** from the dropdown.

---

## 📸 Step 4: Snapshots (Upload 3 screenshots)

Take these 3 screenshots right now. Both servers must be running:
- API: `http://localhost:8000`
- Dashboard: `http://localhost:8501`

Use **Win + Shift + S** to crop screenshots cleanly.

| # | What to Capture | Steps |
|---|---|---|
| **1** | Executive Dashboard + Popular Times Graph | Open `http://localhost:8501` → Tab "📊 Executive" → Show KPIs at top + the Popular Times bar chart below occupancy |
| **2** | Interactive Store Layout | Click tab "🏗️ Store Layout" → Click any zone button (e.g. "Right Aisle") → Screenshot the highlighted yellow box on the blueprint |
| **3** | AI Chatbot in Action | Click tab "💬 Ask Your Store" → Type *"Which zone has the highest footfall?"* → Click Ask → Screenshot the GPT answer |

> [!TIP]
> Take screenshot 3 last so the AI response is visible and impressive. If the chatbot doesn't respond, ensure `OPENAI_API_KEY` is set in `.env`.

---

## 🎥 Step 5: Video URL

Record a 2–3 minute demo and upload to **YouTube (Unlisted)** or **Google Drive (Anyone with link)**.

**Script (hit these beats in order):**

| Time | What to show | What to say |
|---|---|---|
| 0:00–0:20 | Dashboard home tab | *"This is our Store Intelligence System. It converts raw CCTV + POS data into live business intelligence."* |
| 0:20–0:50 | Store Layout tab → click a zone | *"Each button highlights the exact physical zone on the store blueprint — so managers can correlate analytics to actual floor space."* |
| 0:50–1:30 | AI Insights tab → Generate Report | *"One click generates a full executive report using live data injected into OpenAI GPT — no hallucinations, all grounded in actual metrics."* |
| 1:30–2:00 | Ask Your Store tab → ask a question | *"Managers can ask anything in plain English and get a data-backed answer instantly."* |
| 2:00–2:30 | API Docs at `/docs` | *"19 REST endpoints, all documented automatically with FastAPI's Swagger UI."* |
| 2:30–3:00 | Show `events.jsonl` in VS Code | *"The event log follows Purplle's official JSONL schema — 113 events across entry, exit, zone, and queue types."* |

Paste the URL here after uploading: `https://` ___________

---

## 📊 Step 6: Presentation (PDF Pitch Deck)

Create a **10-slide PDF** in Google Slides, Canva, or PowerPoint. Export as PDF. Max 50MB.

| Slide | Title | Content |
|---|---|---|
| 1 | Cover | "Store Intelligence System" · Purplle Tech Challenge 2026 · Your Name |
| 2 | The Problem | "Retail CCTV is dark data. No store manager can see conversion funnels, queue waits, or dwell times." |
| 3 | Our Solution | One-sentence pitch + the 3 main pillars: Vision Pipeline · Analytics Engine · Generative AI |
| 4 | Architecture | Copy the Mermaid diagram from `README.md` (or screenshot it from GitHub preview) |
| 5 | Event Schema | Screenshot of `events.jsonl` first few lines showing `entry`, `zone_entered`, `queue_completed` |
| 6 | Live Dashboard | Screenshot 1 (Executive Tab with Popular Times) |
| 7 | AI Features | Screenshot 3 (Chatbot answer) + a quote of the generated report |
| 8 | Tech Stack | The table from the Description above |
| 9 | Results & Metrics | Bullet points: 113 events · 9 cameras · 2 stores · 19 APIs · Staff excluded · ReID implemented |
| 10 | Future Roadmap | Live CCTV (WebSocket streaming) · GPU inference · Deep ReID embeddings · Kafka event bus |

---

## 🔗 Step 7: Demo Link

```
http://localhost:8501
```

If you cannot deploy live, write this in the field:
```
Run locally — full setup in README.md (2-command startup). Dashboard: http://localhost:8501 | API Docs: http://localhost:8000/docs
```

---

## 📁 Step 8: Repository URL

Push your code to GitHub first:

```powershell
# In your project folder:
git add .
git commit -m "Final submission — Purplle Tech Challenge 2026"
git push origin main
```

> [!CAUTION]
> Before pushing, confirm `.env` is in `.gitignore`. Run: `git status` and verify `.env` does NOT appear in the list of files to be committed.

Paste your GitHub URL: `https://github.com/` ___________

---

## 📦 Step 9: Source Code ZIP (Max 50MB)

Run this in PowerShell to create a clean zip excluding large files:

```powershell
# Navigate to project root
cd "d:\purple-feat-all-improvements\purple-feat-all-improvements"

# Create zip with all essential files, excluding videos, venv, yolo model
Compress-Archive -Path `
  api, dashboard, pipeline, tests, docs, scripts, data\events, data\sales, config.py, `
  requirements.txt, Dockerfile, docker-compose.yml, README.md, DESIGN.md, CHOICES.md, `
  .gitignore, architecture_diagram_v2.md `
  -DestinationPath "..\StoreIntelligence_Final_Submission.zip" -Force

# Verify the zip size
(Get-Item "..\StoreIntelligence_Final_Submission.zip").Length / 1MB
```

The output should show well under 50MB (videos and venv are excluded).

> [!IMPORTANT]
> After creating the ZIP, open it and verify `data/events/events.jsonl` is inside. This is the **critical deliverable** the email specifically called out.

---

## 📋 Step 10: Instructions to Run

Paste this into the "Instructions to Run" field on HackerEarth:

```
## Prerequisites
- Python 3.10+
- OpenAI API Key (for AI Reports & Chatbot)

## Setup (3 commands)

# 1. Create virtual environment & install
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 2. Add your OpenAI API key
# Create a .env file in the project root:
OPENAI_API_KEY=sk-your-key-here

# 3. Start the API
uvicorn api.main:app --host 0.0.0.0 --port 8000

# 4. Start the Dashboard (new terminal)
streamlit run dashboard/app.py

## Access
Dashboard: http://localhost:8501
API Docs:  http://localhost:8000/docs

## Note on Video Files
The 9 CCTV video files (~680MB) are excluded from the ZIP.
Pre-generated event data (data/events/events.jsonl) is included so
the API and Dashboard work immediately without re-running the pipeline.

To re-run the full vision pipeline:
python pipeline/run_pipeline.py --store all

## Docker (Alternative)
docker compose up
# API: http://localhost:8000/docs  |  Dashboard: http://localhost:8501

## Run Tests
pytest tests/ -v
```

---

## 🚀 Final Submit

Once all fields are filled:
1. Click **"Save as Draft"** first and review everything one more time.
2. Check that all 3 screenshots are uploaded.
3. Click **"Publish Submission"**.

> [!NOTE]
> After submitting, HackerEarth will show a confirmation screen. Take a screenshot of it for your records.

---

## 📂 Files Summary (What's in the Submission)

```
✅ data/events/events.jsonl      — 113 JSONL events (entry, exit, zone, queue)
✅ README.md                     — Architecture diagram + quick start
✅ DESIGN.md                     — System design + AI-Assisted Decisions (7 sections)
✅ CHOICES.md                    — 10 engineering decisions incl. schema + API architecture
✅ api/main.py                   — FastAPI (19 endpoints)
✅ pipeline/tracker.py           — YOLOv8 + ByteTrack + official event schema
✅ pipeline/metrics_engine.py    — All business metric calculations
✅ pipeline/ai_insights.py       — OpenAI GPT integration
✅ pipeline/predictive.py        — SciPy regression forecasts
✅ dashboard/app.py              — Streamlit dashboard (5 tabs, light theme)
✅ tests/test_api.py             — pytest API tests
✅ Dockerfile + docker-compose   — Container deployment
✅ requirements.txt              — All dependencies
```
