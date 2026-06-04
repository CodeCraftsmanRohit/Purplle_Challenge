# 🏗️ Store Intelligence System — Architecture Diagrams

**Purplle Tech Challenge 2026 — Round 2**

---

## 1. High-Level System Architecture

```mermaid
graph TB
    subgraph INPUT["📥 Data Sources"]
        V1["🎥 CAM_1<br/>Entrance<br/>1920×1080 @ 30fps"]
        V2["🎥 CAM_2<br/>Floor Main<br/>1920×1080 @ 30fps"]
        V3["🎥 CAM_3<br/>Floor Alt<br/>1920×1080 @ 30fps"]
        V4["🎥 CAM_4<br/>Checkout<br/>1920×1080 @ 25fps"]
        V5["🎥 CAM_5<br/>Exit<br/>1920×1080 @ 25fps"]
        POS["🧾 POS Sales CSV<br/>Brigade Bangalore<br/>10-Apr-2026"]
    end

    subgraph PIPELINE["⚙️ AI Vision Pipeline"]
        YOLO["🤖 YOLOv8n<br/>Person Detection<br/>Confidence: 0.4"]
        BT["🔗 ByteTrack<br/>Multi-Object Tracking"]
        EL["📏 Entry/Exit Line<br/>Crossing Detection"]
        REID["🔄 Re-ID Engine<br/>Cross-Camera Matching"]
        ME["📊 Metrics Engine<br/>Business Logic"]
    end

    subgraph STORAGE["💾 Data Layer"]
        EF["📄 events.jsonl<br/>218 tracking events"]
        GI["📄 global_ids.json<br/>144 unique people"]
        PS["📄 pipeline_summary.json<br/>Run statistics"]
    end

    subgraph API["🌐 FastAPI Backend (v3.0)"]
        CORE["Core Endpoints<br/>/health /metrics /funnel<br/>/anomalies /heatmap"]
        ADV["Advanced Endpoints<br/>/occupancy /dwell /bounce-rate<br/>/journey /queue /reid<br/>/correlation /provenance"]
        AI["AI Endpoints<br/>/store-health /predict<br/>/report /ask /ai-context"]
        REC["Recommendations<br/>/recommendations"]
    end

    subgraph FRONTEND["📺 Streamlit Dashboard"]
        DASH["🏪 Live Dashboard<br/>Auto-refresh every 30s"]
        CHARTS["📈 Plotly Charts<br/>Funnel, Heatmap,<br/>Occupancy, Sales"]
        QA["💬 Ask Your Store<br/>Conversational AI"]
    end

    subgraph EXTERNAL["☁️ External Services"]
        OAI["🧠 OpenAI GPT-4o-mini<br/>AI Reports & Q&A"]
    end

    V1 & V2 & V3 & V4 & V5 --> YOLO
    YOLO --> BT --> EL --> EF
    EF --> REID --> GI
    POS --> ME
    EF --> ME

    EF & GI & PS --> CORE & ADV
    ME --> CORE & ADV & AI & REC
    AI -.->|Optional| OAI

    CORE & ADV & AI & REC --> DASH
    DASH --> CHARTS
    DASH --> QA
    QA -.->|via /ask| AI

    style INPUT fill:#1a1a2e,stroke:#e94560,color:#fff
    style PIPELINE fill:#16213e,stroke:#0f3460,color:#fff
    style STORAGE fill:#1a1a2e,stroke:#533483,color:#fff
    style API fill:#0f3460,stroke:#e94560,color:#fff
    style FRONTEND fill:#533483,stroke:#e94560,color:#fff
    style EXTERNAL fill:#1a1a2e,stroke:#0f3460,color:#fff
```

---

## 2. Data Flow Pipeline

```mermaid
flowchart LR
    subgraph INGEST["1️⃣ Ingestion"]
        MP4["MP4 Video Files<br/>5 Cameras"]
    end

    subgraph DETECT["2️⃣ Detection"]
        FRAME["Frame-by-Frame<br/>Extraction"]
        YOLO["YOLOv8n Inference<br/>Class 0: Person<br/>Conf ≥ 0.4, IoU 0.45"]
    end

    subgraph TRACK["3️⃣ Tracking"]
        BT["ByteTrack<br/>Multi-Object Tracker"]
        LINE["Entry/Exit Line<br/>Y-fraction per camera"]
        ZONE["Zone Classification<br/>entrance → mid_floor<br/>→ checkout"]
    end

    subgraph EVENTS["4️⃣ Event Generation"]
        PD["person_detected"]
        PE["person_entered"]
        PX["person_exited"]
        CP["camera_processed"]
    end

    subgraph ENRICH["5️⃣ Enrichment"]
        REID["Cross-Camera Re-ID<br/>170 tracks → 144 people<br/>25 multi-cam matches"]
        MERGE["POS Sales Merge<br/>20 buyers, ₹44,920 GMV"]
    end

    subgraph METRICS["6️⃣ Business Metrics"]
        FF["Footfall: 144"]
        CONV["Conversion: 13.89%"]
        FUN["Funnel: 144→60→60→20"]
        HEAT["Heatmap: 3 zones"]
        HEALTH["Health Score: 61/100"]
        PRED["Predictions"]
        RECS["Recommendations"]
    end

    MP4 --> FRAME --> YOLO --> BT --> LINE --> ZONE
    ZONE --> PD & PE & PX & CP
    PD & PE & PX & CP --> REID --> MERGE
    MERGE --> FF & CONV & FUN & HEAT & HEALTH & PRED & RECS

    style INGEST fill:#2d3436,stroke:#00b894,color:#fff
    style DETECT fill:#2d3436,stroke:#00cec9,color:#fff
    style TRACK fill:#2d3436,stroke:#0984e3,color:#fff
    style EVENTS fill:#2d3436,stroke:#6c5ce7,color:#fff
    style ENRICH fill:#2d3436,stroke:#e17055,color:#fff
    style METRICS fill:#2d3436,stroke:#fdcb6e,color:#fff
```

---

## 3. API Endpoint Architecture

```mermaid
graph TD
    APP["🌐 FastAPI App<br/>Port 8000<br/>CORS: *"]

    subgraph CORE["Core Endpoints"]
        H["GET /health<br/>Service status"]
        M["GET /metrics<br/>Full snapshot"]
        F["GET /funnel<br/>4-stage conversion funnel"]
        A["GET /anomalies<br/>Crowd surge, loitering"]
        HM["GET /heatmap<br/>Zone dwell counts"]
    end

    subgraph ADVANCED["Advanced Metrics"]
        OC["GET /occupancy<br/>Time-series occupancy"]
        SL["GET /sales<br/>Hourly sales breakdown"]
        DW["GET /dwell<br/>Dwell time buckets"]
        BR["GET /bounce-rate<br/>% visitors < 60s"]
        CE["GET /checkout-efficiency<br/>Checkout conversion %"]
        JR["GET /journey<br/>Zone-to-zone transitions"]
        QU["GET /queue<br/>Queue formation events"]
        RI["GET /reid<br/>Cross-camera Re-ID"]
        PR["GET /provenance<br/>Data scope transparency"]
        CR["GET /correlation<br/>Footfall ↔ Sales"]
    end

    subgraph INTELLIGENCE["AI Intelligence"]
        SH["GET /store-health<br/>Score 0-100, no LLM"]
        PD["GET /predict<br/>Next-hour footfall,<br/>peak analysis"]
        AC["GET /ai-context<br/>Structured context dict"]
        RP["GET /report<br/>GPT-generated report"]
        AK["POST /ask<br/>Conversational Q&A"]
    end

    subgraph BUSINESS["Business"]
        RC["GET /recommendations<br/>Staffing, placement,<br/>checkout optimization"]
    end

    APP --> CORE & ADVANCED & INTELLIGENCE & BUSINESS

    subgraph DATA["Data Sources"]
        EV["events.jsonl"]
        GID["global_ids.json"]
        CSV["Sales CSV"]
    end

    CORE & ADVANCED & INTELLIGENCE & BUSINESS -.-> DATA

    style APP fill:#e94560,stroke:#fff,color:#fff
    style CORE fill:#0f3460,stroke:#e94560,color:#fff
    style ADVANCED fill:#16213e,stroke:#533483,color:#fff
    style INTELLIGENCE fill:#533483,stroke:#e94560,color:#fff
    style BUSINESS fill:#1a1a2e,stroke:#0f3460,color:#fff
    style DATA fill:#2d3436,stroke:#fdcb6e,color:#fff
```

---

## 4. Docker Deployment Architecture

```mermaid
graph TB
    subgraph DOCKER["🐳 Docker Compose"]
        subgraph SVC1["Container: store_pipeline"]
            P1["python pipeline/run_pipeline.py"]
            P1V["Volumes:<br/>videos (ro), events (rw),<br/>sales (ro)"]
        end

        subgraph SVC2["Container: store_api"]
            P2["uvicorn api.main:app<br/>Port 8000"]
            P2V["Volumes:<br/>events (ro), sales (ro)"]
        end

        subgraph SVC3["Container: store_dashboard"]
            P3["streamlit run dashboard/app.py<br/>Port 8501"]
            P3V["Volumes:<br/>events (ro), sales (ro)"]
        end
    end

    NET["🔗 store_net<br/>Bridge Network"]
    USER["👤 User Browser"]

    SVC1 -->|depends_on| SVC2
    SVC2 -->|depends_on| SVC3
    SVC1 & SVC2 & SVC3 --- NET

    USER -->|":8000/docs"| SVC2
    USER -->|":8501"| SVC3

    style DOCKER fill:#1a1a2e,stroke:#0db4b9,color:#fff
    style SVC1 fill:#16213e,stroke:#e94560,color:#fff
    style SVC2 fill:#16213e,stroke:#00b894,color:#fff
    style SVC3 fill:#16213e,stroke:#6c5ce7,color:#fff
    style NET fill:#2d3436,stroke:#fdcb6e,color:#fff
    style USER fill:#e94560,stroke:#fff,color:#fff
```

---

## 5. Component Dependency Map

```mermaid
graph BT
    CONFIG["⚙️ config.py<br/>All tunable parameters"]

    TRACKER["pipeline/tracker.py<br/>YOLOv8 + ByteTrack"]
    RUNPIPE["pipeline/run_pipeline.py<br/>Orchestrator"]
    REID["pipeline/reid.py<br/>Cross-camera Re-ID"]
    METRICS["pipeline/metrics_engine.py<br/>25+ business metrics"]
    PREDICT["pipeline/predictive.py<br/>Trend forecasting"]
    AIINSIGHT["pipeline/ai_insights.py<br/>Health score, GPT reports"]
    RECS["pipeline/recommendations.py<br/>Business recommendations"]

    APIMAIN["api/main.py<br/>FastAPI REST server"]
    DASHAPP["dashboard/app.py<br/>Streamlit UI"]

    TEST["tests/test_api.py<br/>22 test cases"]

    CONFIG --> TRACKER & RUNPIPE & METRICS & APIMAIN
    TRACKER --> RUNPIPE
    REID --> RUNPIPE
    METRICS --> APIMAIN
    PREDICT --> APIMAIN
    AIINSIGHT --> APIMAIN
    RECS --> APIMAIN
    APIMAIN --> DASHAPP
    APIMAIN --> TEST

    style CONFIG fill:#fdcb6e,stroke:#2d3436,color:#2d3436
    style TRACKER fill:#0984e3,stroke:#fff,color:#fff
    style RUNPIPE fill:#00b894,stroke:#fff,color:#fff
    style REID fill:#e17055,stroke:#fff,color:#fff
    style METRICS fill:#6c5ce7,stroke:#fff,color:#fff
    style PREDICT fill:#00cec9,stroke:#fff,color:#fff
    style AIINSIGHT fill:#e94560,stroke:#fff,color:#fff
    style RECS fill:#fd79a8,stroke:#fff,color:#fff
    style APIMAIN fill:#0f3460,stroke:#e94560,color:#fff
    style DASHAPP fill:#533483,stroke:#e94560,color:#fff
    style TEST fill:#2d3436,stroke:#00b894,color:#fff
```

---

## 6. File Structure Map

```
store_intelligence/
│
├── 📁 pipeline/                    ← AI & Business Logic Layer
│   ├── tracker.py                  ← YOLOv8 + ByteTrack (13 KB)
│   ├── run_pipeline.py             ← Orchestrates 5 cameras (4 KB)
│   ├── reid.py                     ← Cross-camera Re-ID (7 KB)
│   ├── metrics_engine.py           ← 25+ metric functions (25 KB) ⭐ Largest
│   ├── predictive.py               ← Trend forecasting (5 KB)
│   ├── ai_insights.py              ← Health score + GPT (12 KB)
│   └── recommendations.py          ← Business recommendations (8 KB)
│
├── 📁 api/
│   └── main.py                     ← FastAPI REST server, 18+ endpoints (12 KB)
│
├── 📁 dashboard/
│   └── app.py                      ← Streamlit live dashboard (37 KB) ⭐ Largest file
│
├── 📁 data/
│   ├── 📁 videos/                  ← CAM_1.mp4 ... CAM_5.mp4 (~680 MB total)
│   ├── 📁 events/                  ← Generated: events.jsonl, global_ids.json
│   └── 📁 sales/                   ← POS CSV (45 KB)
│
├── 📁 tests/
│   └── test_api.py                 ← 22 test cases (8 KB)
│
├── 📁 docs/
│   ├── DESIGN.md                   ← System architecture doc (9 KB)
│   └── CHOICES.md                  ← Engineering decisions (5 KB)
│
├── config.py                       ← Central configuration (5 KB)
├── requirements.txt                ← 14 dependencies
├── Dockerfile                      ← Container image
├── docker-compose.yml              ← 3-service orchestration
└── yolov8n.pt                      ← Pre-trained YOLO model (6.5 MB)
```
