# 🚀 Purplle Tech Challenge 2026 — Submission Preparation Guide

---

## 📝 Form Fields — Ready to Copy

---

### 1. Title

```
Store Intelligence System — AI-Powered Retail Analytics from CCTV + POS Data
```

---

### 2. Description (copy the text below)

```
## Store Intelligence System

An end-to-end AI-powered store analytics platform that transforms raw CCTV footage
from 5 in-store cameras into actionable retail intelligence, merged with Point-of-Sale
(POS) transaction data.

### 🔑 Key Features

- **AI-Powered Person Detection & Tracking** — YOLOv8 + ByteTrack processes 5 camera
  feeds to detect, track, and count customers in real time
- **Cross-Camera Re-Identification** — Deduplicates the same person seen across
  multiple cameras (170 tracks → 144 unique visitors, 25 cross-camera matches)
- **4-Stage Conversion Funnel** — Entered → Browsed → Reached Checkout → Purchased
- **Store Health Score** — Composite 0-100 score across Traffic, Conversion, Safety,
  and Engagement dimensions
- **Predictive Analytics** — Next-hour footfall forecast, peak hour prediction,
  conversion trend analysis using scipy regression
- **AI-Powered Reports & Q&A** — GPT-4o-mini generates executive reports and answers
  natural language questions about store performance
- **Business Recommendations** — Rule-based staffing optimization, product placement
  suggestions, and checkout friction analysis
- **Zone Heatmaps & Customer Journey** — Visualize how customers flow through
  entrance → mid-floor → checkout zones
- **Anomaly Detection** — Crowd surge, loitering, empty store, and queue formation alerts
- **Data Provenance** — Transparent about data scope mismatches between CCTV sample
  clips and full-day POS data

### 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Detection | YOLOv8n (ultralytics) |
| Tracking | ByteTrack |
| Analytics | pandas, scipy, numpy |
| AI/LLM | OpenAI GPT-4o-mini |
| API | FastAPI (18+ REST endpoints) |
| Dashboard | Streamlit + Plotly |
| Deployment | Docker Compose |
| Testing | pytest (22 tests, all passing) |

### 📊 Results

- **144 unique visitors** identified across 5 cameras
- **25 cross-camera matches** via Re-ID
- **₹44,920 total GMV** from 20 buyers, 24 orders
- **Store Health Score: 61/100 (Fair)**
- **22/22 API tests passing**
```

---

### 3. Theme

> Select whichever theme mentions **AI/ML**, **Computer Vision**, **Retail Analytics**, or **Data Intelligence**. If there's a generic "Open Innovation" or "AI for Retail" theme, pick that.

---

### 4. Snapshots (Screenshots Needed)

You need to take these screenshots. Here's how:

> [!IMPORTANT]
> Start the API and Dashboard first, then take screenshots:
> ```bash
> # Terminal 1
> uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
> 
> # Terminal 2
> streamlit run dashboard/app.py
> ```

**Take these 4-5 screenshots:**

| # | What to Screenshot | How |
|---|-------------------|-----|
| 1 | **Dashboard — Executive Tab** | Open `http://localhost:8501`, show the KPIs + Funnel + Charts |
| 2 | **Dashboard — Operations Tab** | Click "🔧 Operations" tab, show staffing recs + heatmap |
| 3 | **Dashboard — AI Insights Tab** | Click "🤖 AI Insights" tab, show health score + predictions |
| 4 | **API Docs (Swagger)** | Open `http://localhost:8000/docs`, show all 18 endpoints |
| 5 | **Pipeline Terminal Output** | Screenshot of the pipeline completing (from your earlier run) |

**Tips:**
- Use `Win + Shift + S` to take clean screenshots
- Crop to just the browser/terminal window
- Save as PNG, keep under 3MB each

---

### 5. Video URL

You need to **record a 2-3 minute demo video**. Here's a suggested script:

**Recording Tool:** Use [OBS Studio](https://obsproject.com/) (free) or Windows built-in `Win + G` Game Bar.

**Video Script (2-3 mins):**

```
0:00 - 0:20  → Intro: "This is Store Intelligence System for Purplle Tech Challenge"
0:20 - 0:40  → Show pipeline running in terminal (fast forward if needed)
0:40 - 1:20  → Show Dashboard — KPIs, Funnel chart, Occupancy timeline
1:20 - 1:40  → Show Operations tab — Staffing recs, Heatmap
1:40 - 2:00  → Show AI Insights — Health Score, Predictions
2:00 - 2:20  → Show "Ask Your Store" — type a question, get AI answer
2:20 - 2:40  → Show API docs at /docs — demonstrate a live API call
2:40 - 3:00  → Closing: mention 22 tests passing, Docker support, 5 cameras
```

**Upload to:** YouTube (unlisted) or Google Drive (share link with "Anyone with link")

---

### 6. Presentation (Pitch Deck)

> [!TIP]
> Create a 8-10 slide Google Slides/PowerPoint deck. Export as PDF. Suggested slides:

| Slide | Content |
|-------|---------|
| 1 | Title: "Store Intelligence System" + team name |
| 2 | Problem: Retail stores have CCTV but no insights |
| 3 | Solution: AI converts CCTV → business intelligence |
| 4 | Architecture diagram (use the one I created earlier) |
| 5 | Demo screenshots — Dashboard + API |
| 6 | Key metrics: 144 visitors, 25 Re-ID matches, 18 APIs, 22 tests |
| 7 | Tech stack table |
| 8 | Engineering decisions (from CHOICES.md) |
| 9 | Future scope: Live CCTV, GPU inference, Kafka streaming |
| 10 | Thank you + links |

---

### 7. Demo Link

If you can deploy it somewhere, great. Otherwise use your localhost links:

```
http://localhost:8501 (Dashboard)
http://localhost:8000/docs (API Docs)
```

> [!TIP]
> **Free deployment options:**
> - **API:** Deploy on [Render](https://render.com) or [Railway](https://railway.app) (free tier)
> - **Dashboard:** Deploy on [Streamlit Cloud](https://streamlit.io/cloud) (free, connects to GitHub)
> - If deploying is too complex, just mention in the demo link field: "Run locally — see Instructions to Run"

---

### 8. Repository URL

Push your code to GitHub:

```bash
# If not already a repo:
cd "C:\Users\Rohit Kumar\Downloads\purple-feat-all-improvements\purple-feat-all-improvements"
git init
git add .
git commit -m "Store Intelligence System - Purplle Tech Challenge 2026"
git remote add origin https://github.com/YOUR_USERNAME/purple-store-intelligence.git
git push -u origin main
```

> [!CAUTION]
> **Before pushing, make sure `.env` is in `.gitignore`!** Your OpenAI API key is in `.env` — it must NOT be pushed to GitHub. Your `.gitignore` already covers `.env*`, so you're safe as long as you don't force-add it.

---

### 9. Source Code (ZIP file)

Create a zip **excluding** large files:

```powershell
# Run this from PowerShell:
cd "C:\Users\Rohit Kumar\Downloads\purple-feat-all-improvements\purple-feat-all-improvements"

# Create zip excluding videos, venv, git, and model weights
Compress-Archive -Path api, dashboard, pipeline, tests, docs, scripts, data\events, data\sales, config.py, requirements.txt, Dockerfile, docker-compose.yml, README.md, .gitignore -DestinationPath "..\StoreIntelligence_Submission.zip" -Force
```

> This will create a zip under 50MB (excludes the ~680MB video files, ~6.5MB yolov8n.pt, and venv).

---

### 10. Instructions to Run (copy this)

```
## Prerequisites
- Python 3.10+ installed
- pip (Python package manager)

## Setup & Run (3 steps)

### Step 1: Install dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Step 2: Run the AI pipeline (processes 5 CCTV camera videos)
```bash
python pipeline/run_pipeline.py
```
⏱ Takes ~15 minutes on CPU. Processes all 5 cameras, generates events.jsonl.

### Step 3: Start the API server
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```
API docs available at: http://localhost:8000/docs

### Step 4: Start the Dashboard
```bash
streamlit run dashboard/app.py
```
Dashboard available at: http://localhost:8501

## Optional: Run with Docker
```bash
docker compose up
```
API: http://localhost:8000/docs | Dashboard: http://localhost:8501

## Optional: Set OpenAI key for AI features
```bash
# Create .env file in project root:
OPENAI_API_KEY=your-key-here
```

## Running Tests
```bash
pytest tests/ -v
```
All 22 tests should pass.

## Note on Video Files
The 5 camera video files (CAM_1.mp4 to CAM_5.mp4) are ~680MB total.
Place them in `data/videos/` before running the pipeline.
If videos are not included in the zip, pre-generated event data
(events.jsonl) is included so the API and Dashboard work immediately.
```

---

## ✅ Pre-Submission Checklist

- [ ] **Title** filled in
- [ ] **Description** filled in (with formatting)
- [ ] **Theme** selected
- [ ] **4-5 Screenshots** taken and uploaded (Dashboard, API docs, terminal)
- [ ] **Demo Video** recorded and uploaded to YouTube/Drive
- [ ] **Pitch Deck** created (8-10 slides, exported as PDF)
- [ ] **Demo Link** provided (localhost or deployed URL)
- [ ] **GitHub Repo** created and URL provided
- [ ] **Source Code ZIP** created (under 50MB, no videos/venv)
- [ ] **Instructions to Run** filled in
- [ ] **`.env` NOT in the zip/repo** (API key safety ⚠️)
- [ ] **Pre-generated data included** (events.jsonl, global_ids.json, pipeline_summary.json)
- [ ] Test one more time: `pytest tests/ -v` → 22/22 passing

---

## ⚡ Quick Priority Order (If Short on Time)

1. ✍️ Fill in Title + Description + Instructions to Run (copy from above — 5 mins)
2. 📸 Take 3-4 screenshots of dashboard + API docs (5 mins)
3. 📦 Create the ZIP file (2 mins)
4. 🔗 Push to GitHub (5 mins)
5. 🎥 Record a quick screen recording (10 mins)
6. 📊 Create pitch deck (30 mins — skip if very tight on time)
