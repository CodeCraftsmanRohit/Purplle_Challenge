# 🏗️ VisionMind: Enterprise Architecture Diagrams

**Purplle Tech Challenge 2026 — Round 2 Finalist Submission**

This document outlines the ultra-scalable, mathematically robust, and AI-driven architecture powering the VisionMind Retail Analytics platform.

---

## 1. 🏢 Multi-Store Global Architecture

The top-level architecture visualizes the seamless integration of parallel video processing across geographic locations, centralized API handling, and GenAI output.

```mermaid
graph TB
    subgraph EDGE["📡 Edge Ingestion Layer"]
        subgraph S1["🏬 Store 1 (Brigade Road)"]
            C1["🎥 Entrance (CAM_1)"]
            C2["🎥 Aisle (CAM_2)"]
            C3["🎥 Shelf (CAM_3)"]
            C4["🎥 Checkout (CAM_4/5)"]
        end
        subgraph S2["🏬 Store 2 (Mumbai)"]
            C6["🎥 Entrance"]
            C7["🎥 Billing"]
        end
        POS["🧾 POS Sales Terminal (7-col)"]
    end

    subgraph VISION["🧠 AI Vision Core (Local)"]
        YOLO["YOLOv8n<br/>Object Detection"]
        BT["ByteTrack<br/>Motion Tracking"]
        ZONES["Spatial Polygon Intersectors<br/>Bounding Box Math"]
    end

    subgraph DATA["🗄️ Data Lake & Cache"]
        EV["Event Logs<br/>(zone_entered, entry, exit)"]
        STATS["Pipeline Stats<br/>(Execution Telemetry)"]
    end

    subgraph BACKEND["⚡ FastAPI Enterprise Backend"]
        ROUTERS["18+ Modular REST Routers"]
        ENGINES["Scipy Regression Engines<br/>Conversion Forecasting"]
    end

    subgraph GENAI["🤖 OpenAI LLM Layer"]
        PROMPTS["Dynamic Prompt Injection<br/>Context: Live Metrics"]
        GPT["GPT-4o-mini API<br/>Analysis & Q&A"]
    end

    subgraph CLIENT["🖥️ Digital Twin UI (Streamlit)"]
        UI_DASH["Interactive Multi-Store Dash"]
        UI_MAP["Dynamic Polygon Floorplans"]
        UI_CHAT["Natural Language Terminal"]
    end

    C1 & C2 & C3 & C4 & C6 & C7 --> YOLO
    POS --> BACKEND
    YOLO --> BT --> ZONES --> EV
    EV & STATS --> BACKEND
    BACKEND <-->|Live Metrics vs Insight| GENAI
    BACKEND --> CLIENT
    CLIENT <-->|User Queries| GENAI

    style EDGE fill:#1E2749,stroke:#F4D35E,color:#fff
    style VISION fill:#273469,stroke:#E07A5F,color:#fff
    style DATA fill:#30343F,stroke:#81B29A,color:#fff
    style BACKEND fill:#1B2A41,stroke:#3D5A80,color:#fff
    style GENAI fill:#293241,stroke:#EE6C4D,color:#fff
    style CLIENT fill:#1A1A24,stroke:#98C1D9,color:#fff
```

---

## 2. 🧬 Real-Time Data Transformation Pipeline

How raw MP4 pixels are mathematically converted into high-value business metrics.

```mermaid
flowchart LR
    subgraph PHASE1["1️⃣ Extraction"]
        VID["Concurrent MP4 Threads"]
        FR["Frame Sampling<br/>(30 FPS → Processing Rate)"]
    end

    subgraph PHASE2["2️⃣ Computer Vision"]
        INFER["YOLOv8 Inference<br/>(Class: 0 Person)"]
        TRACK["ByteTrack ID Assigner<br/>(Kalman Filter)"]
    end

    subgraph PHASE3["3️⃣ Spatial Math"]
        BBOX["Extract (x, y, w, h)<br/>Center-point Calc"]
        POLY["Point-in-Polygon Check<br/>config.py Zone Arrays"]
    end

    subgraph PHASE4["4️⃣ Telemetry Logging"]
        EMIT["Event Emitter<br/>(Threshold Debouncing)"]
        JSONL["Append to events.jsonl<br/>O(1) Write Speed"]
    end

    subgraph PHASE5["5️⃣ Business Fusion"]
        MERGE["Timestamp Alignment<br/>Footfall vs POS Order_Time"]
        AGGR["Metrics Engine<br/>Funnel, Dwell, Bounce"]
    end

    VID --> FR --> INFER --> TRACK --> BBOX --> POLY --> EMIT --> JSONL --> MERGE --> AGGR

    style PHASE1 fill:#2b2d42,stroke:#edf2f4,color:#fff
    style PHASE2 fill:#8d99ae,stroke:#2b2d42,color:#fff
    style PHASE3 fill:#ef233c,stroke:#2b2d42,color:#fff
    style PHASE4 fill:#d90429,stroke:#2b2d42,color:#fff
    style PHASE5 fill:#2b2d42,stroke:#ef233c,color:#fff
```

---

## 3. 🌐 API Endpoint Topology

The system exposes a massive, highly granular API surface. 

```mermaid
graph TD
    API["🚀 uvicorn api.main:app"]

    subgraph TIER1["Core Telemetry"]
        H["GET /health"]
        M["GET /metrics"]
        F["GET /funnel"]
        A["GET /anomalies"]
        HM["GET /heatmap"]
    end

    subgraph TIER2["Advanced Analytics"]
        OC["GET /occupancy"]
        SL["GET /sales"]
        DW["GET /dwell"]
        BR["GET /bounce-rate"]
        CE["GET /checkout-efficiency"]
        JR["GET /journey"]
        QU["GET /queue"]
        RI["GET /reid"]
        PR["GET /provenance"]
        CR["GET /correlation"]
    end

    subgraph TIER3["Predictive & Generative"]
        SH["GET /store-health"]
        PD["GET /predict<br/>(SciPy Forecasts)"]
        AC["GET /ai-context<br/>(System State)"]
        RP["GET /report<br/>(GPT-4o)"]
        AK["POST /ask<br/>(GPT-4o)"]
    end

    API --> TIER1 & TIER2 & TIER3

    style API fill:#1B263B,stroke:#E0E1DD,color:#fff
    style TIER1 fill:#415A77,stroke:#E0E1DD,color:#fff
    style TIER2 fill:#778DA9,stroke:#E0E1DD,color:#fff
    style TIER3 fill:#0D1B2A,stroke:#E0E1DD,color:#fff
```

---

## 4. 💬 Generative AI Flow (OpenAI Integration)

How physical store constraints are successfully passed into a Large Language Model to prevent hallucination and enforce absolute mathematical accuracy.

```mermaid
sequenceDiagram
    participant User as Streamlit UI
    participant API as FastAPI Backend
    participant Engine as Metrics & Predictive Engines
    participant Prompt as Prompt Compiler
    participant GPT as OpenAI GPT-4o-mini

    User->>API: GET /report (or POST /ask)
    API->>Engine: Request aggregate state
    Engine-->>API: Returns {footfall, GMV, funnel, anomalies}
    API->>Prompt: Inject metrics into strict system prompt
    Note over Prompt: "You are an expert analyst. Do not hallucinate.<br/>Store 1 GMV: ₹34,332. Anomalies: 1."
    Prompt->>GPT: Transmit Context + User Query
    GPT-->>API: Streamed / Formatted Markdown Response
    API-->>User: Rendered AI Executive Summary
```

---

## 5. 🧩 File Component & Dependency Graph

```mermaid
graph BT
    CONFIG["⚙️ config.py<br/>Ultimate Source of Truth<br/>(Zones, Layouts, Dicts)"]

    TRACK["pipeline/tracker.py<br/>Video Processor"]
    RUN["pipeline/run_pipeline.py<br/>Thread Orchestrator"]
    ENG["pipeline/metrics_engine.py<br/>Core Calculations"]
    PRED["pipeline/predictive.py<br/>Statistical Models"]
    AI["pipeline/ai_insights.py<br/>LLM API Wrappers"]

    API["api/main.py<br/>REST Gateway"]
    DASH["dashboard/app.py<br/>Streamlit Frontend"]

    CONFIG --> TRACK & ENG & RUN & API & DASH
    TRACK --> RUN
    ENG --> API
    PRED --> API
    AI --> API
    API <--> DASH

    style CONFIG fill:#3C096C,stroke:#E0AAFF,color:#fff
    style TRACK fill:#5A189A,stroke:#E0AAFF,color:#fff
    style RUN fill:#7B2CBF,stroke:#E0AAFF,color:#fff
    style ENG fill:#9D4EDD,stroke:#E0AAFF,color:#fff
    style PRED fill:#C77DFF,stroke:#E0AAFF,color:#fff
    style AI fill:#E0AAFF,stroke:#3C096C,color:#000
    style API fill:#10002B,stroke:#E0AAFF,color:#fff
    style DASH fill:#240046,stroke:#E0AAFF,color:#fff
```
