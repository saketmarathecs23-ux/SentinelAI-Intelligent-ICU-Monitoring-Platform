# ICU Vitals Clinical Decision Support System

A modular AI-powered Clinical Decision Support System (CDSS) for ICU patient monitoring. This project simulates real-time vital signs, performs risk assessment, anomaly detection, trend analysis, and provides prioritized clinical alerts through a modern dashboard.

## Features

### AI Clinical Engines

| Engine | Description | Algorithm |
|--------|-------------|-----------|
| **Risk Scoring** | MEWS-based early warning score | Modified Early Warning Score (0-14) |
| **Anomaly Detection** | Detects physiological outliers | Isolation Forest with rolling buffer |
| **Trend Analysis** | Tracks vital sign trajectories | Weighted rolling-window regression |
| **Alert Prioritization** | Generates actionable alerts | Multi-signal fusion (risk + anomaly + trend) |
| **Explainability** | Human-readable clinical reasoning | Rule-based explanation generator |

### Dashboard

- **Real-time vitals display** — HR, BP, SpO2, Temperature, RR, MAP
- **Alert status panel** — NORMAL / WARNING / CRITICAL with color-coded visuals
- **Scenario simulation** — Switch between Stable, Tachycardia, Hypotension, Sepsis
- **Glassmorphism UI** — Modern clinical aesthetic with Inter font
- **Live indicator** — Pulsing green dot showing real-time data stream

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     DATA STREAMING LAYER                        │
│  simulator.py → data_stream_generator.py → ingestion_layer.py  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                     PREPROCESSING LAYER                         │
│         preprocessing.py (SMA smoothing, clamping)              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      AI ANALYSIS LAYER                          │
│  risk_engine.py → anomaly_engine.py → trend_engine.py          │
│                         ↓                                       │
│                  alert_engine.py                                │
│                         ↓                                       │
│               explainability_engine.py                          │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                        API LAYER                                │
│              FastAPI (api.py) - REST + WebSocket                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                     FRONTEND LAYER                              │
│            Next.js Dashboard (icu-dashboard/)                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install fastapi uvicorn websockets pandas scikit-learn

# Start the API server
python -m uvicorn api:app --reload --port 8000
```

### Frontend Setup

```bash
cd icu-dashboard

# Install dependencies
npm install

# Start development server
npm run dev
```

Open http://localhost:3000 to view the dashboard.

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/snapshot` | GET | Current vitals with full AI analysis |
| `/scenarios` | GET | List available simulation scenarios |
| `/status` | GET | Simulator status |
| `/set_scenario` | POST | Switch simulation scenario |
| `/ws/stream` | WebSocket | Real-time vitals stream |
| `/docs` | GET | Interactive Swagger documentation |

### Example Response (`/snapshot`)

```json
{
  "timestamp": "2026-02-10T10:00:00Z",
  "scenario": "stable",
  "HR": 72,
  "BP_sys": 120,
  "BP_dia": 80,
  "SpO2": 98,
  "RR": 14,
  "Temp": 37.0,
  "risk_assessment": {
    "mews_score": 1,
    "risk_level": "LOW",
    "clinical_risk_score": 0.077
  },
  "anomaly_detection": {
    "is_anomaly": false,
    "anomaly_score": 0.12
  },
  "trend_analysis": {
    "trend_status": "STABLE",
    "trend_score": -0.1
  },
  "clinical_alert": {
    "alert_level": "NORMAL",
    "alert_reason": "Vitals within acceptable range"
  },
  "alert_level": "NORMAL"
}
```

---

## Project Structure

```
ICU-vitals-summariser/
├── api.py                    # FastAPI REST + WebSocket server
├── config.py                 # Configuration constants
├── simulator.py              # Vital signs generator
├── scenarios.py              # Medical scenario definitions
├── preprocessing.py          # Data cleaning (SMA, clamping)
├── risk_engine.py            # MEWS scoring engine
├── anomaly_engine.py         # Isolation Forest anomaly detection
├── trend_engine.py           # Rolling window trend analysis
├── alert_engine.py           # Alert prioritization logic
├── explainability_engine.py  # Human-readable explanations
├── evaluation_engine.py      # Performance metrics
├── run_evaluation.py         # Evaluation runner script
├── main.py                   # Full pipeline runner
│
└── icu-dashboard/            # Next.js Frontend
    ├── components/
    │   ├── Navbar.tsx
    │   ├── VitalsCard.tsx
    │   ├── PatientInfo.tsx
    │   ├── LLMPanel.tsx
    │   ├── ScenarioControls.tsx
    │   └── CriticalToast.tsx
    ├── lib/
    │   └── api.ts            # API client
    ├── pages/
    │   ├── _app.tsx
    │   └── index.tsx
    └── styles/
        └── globals.css
```

---

## Evaluation Metrics

Run the evaluation suite:

```bash
python run_evaluation.py
```

Sample output:

```
============================================================
         ICU CLINICAL DECISION SUPPORT - EVALUATION REPORT
============================================================
Total Samples Evaluated     : 100
Alert Accuracy              : 88.0%
False Positive Rate         : 0.7%
Mean Alert Latency          : 1.2 samples
============================================================
```

---

## Medical Scenarios

| Scenario | Description | Key Characteristics |
|----------|-------------|---------------------|
| **Stable** | Healthy baseline | Normal vitals |
| **Tachycardia** | Elevated heart rate | HR 100-130 bpm |
| **Hypotension** | Low blood pressure | BP < 90/60 mmHg |
| **Sepsis** | Systemic infection | High HR, fever, low BP |

---

## Tech Stack

**Backend:**
- Python 3.10+
- FastAPI + Uvicorn
- scikit-learn (Isolation Forest)
- pandas

**Frontend:**
- Next.js 13
- TypeScript
- Tailwind CSS
- Inter font (Google Fonts)

---

## License

MIT License

---

## Acknowledgments

- MEWS scoring based on NHS Early Warning Score guidelines
- Isolation Forest algorithm from scikit-learn
- UI inspired by modern clinical monitoring systems
#   S e n t i n e l A I - I n t e l l i g e n t - I C U - M o n i t o r i n g - P l a t f o r m  
 