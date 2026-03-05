# <img src="assets/logoo.png" alt="ICTS Logo" width="30" /> ICTS — Intelligent Clinical Trajectory System

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-ff4b4b.svg)](https://streamlit.io)
[![LightGBM](https://img.shields.io/badge/ML-LightGBM-green.svg)](https://lightgbm.readthedocs.io)

> **Next-generation ICU decision support** — fusing patient timelines, organ reserve intelligence, and clinical contradiction detection to predict outcomes before they happen.

<p align="center">
  <img src="assets/logoo.png" alt="ICTS Logo" width="100" />
</p>

---

## <img src="assets/logoo.png" alt="ICTS Logo" width="30" /> What is ICTS?

ICTS is an **AI-powered clinical intelligence system** built for the **ACUHIT Hackathon 2026** (Acıbadem University — Future of Health Technologies). It moves beyond static scoring (SOFA, APACHE) by analyzing **how patients change over time**, fusing labs, vitals, and clinical notes into a unified intelligence layer.

### Three Core Modules

| Module | What it does | Key Innovation |
|--------|-------------|----------------|
| **A: Trajectory Engine** | Fuses labs, vitals, and notes into unified timelines | Event density & velocity as features — captures intervention urgency |
| **B: Organ Reserve (MORS)** | Dynamic 0–100 scores for Cardiac, Respiratory, Renal, Inflammatory | Weighted harmonic mean (GRI) — one failing organ dominates |
| **C: Contradiction Detector** | NLP compares note claims vs. objective data | Detects when docs say "improving" but data shows otherwise |

### Fusion → Predictions

All module outputs merge into a **unified feature matrix** → **LightGBM** multi-target model predicting:

- 🏥 **Prognosis** — improving / stable / worsening
- ⏱️ **Length of Stay** — days with confidence intervals
- 🔬 **Procedure Needs** — multi-label prediction
- 📊 **Resource Allocation** — ward-level forecast

---

## 🚀 Setup & Installation

### Prerequisites

| Requirement | Version | Check |
|------------|---------|-------|
| Python | 3.11+ | `python --version` |
| pip | latest | `pip --version` |
| Git | any | `git --version` |

### Step 1: Clone the Repository

```bash
git clone https://github.com/ACUHIT/icts.git
cd icts
```

### Step 2: Create a Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
# Using Poetry (recommended)
pip install poetry
poetry install

# OR using pip directly
pip install -r requirements.txt
```

> **Note:** If `requirements.txt` is not present, generate it from Poetry:
> ```bash
> poetry export -f requirements.txt --output requirements.txt
> ```

### Step 4: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and set your values:
# - GEMINI_API_KEY=your_api_key_here  (for advanced NLP features)
# - ICTS_ENV=development
# - ICTS_RANDOM_SEED=42
```

**Environment Variables Reference:**

| Variable | Default | Description |
|----------|---------|-------------|
| `ICTS_ENV` | `development` | Environment mode |
| `ICTS_LOG_LEVEL` | `INFO` | Logging level |
| `ICTS_RANDOM_SEED` | `42` | Reproducibility seed |
| `ICTS_MODEL_TYPE` | `lightgbm` | ML model backend |
| `ICTS_SHAP_ENABLED` | `true` | Enable SHAP explainability |
| `GEMINI_API_KEY` | — | Google Gemini API key for NLP |
| `ICTS_DATA_DIR` | `./data` | Data directory path |
| `ICTS_MODEL_DIR` | `./models` | Model artifacts path |

### Step 5: Run the Pipeline

```bash
# Generate synthetic data + run full pipeline
poetry run python run_pipeline.py --synthetic --n-patients 100

# Run with ablation study
poetry run python run_pipeline.py --synthetic --ablation
```

### Step 6: Launch the Dashboard

```bash
# Start the Streamlit dashboard
poetry run streamlit run src/icts/dashboard/app.py

# Dashboard opens at: http://localhost:8501
```

### Step 7 (Optional): Start the API

```bash
# Development server
poetry run uvicorn icts.api.app:create_app --factory --reload

# API docs: http://localhost:8000/docs
```

---

## 🖥️ Dashboard

The ICTS dashboard is a **premium dark-themed** Streamlit application:

| Page | Description |
|------|-------------|
| **📊 Overview** | System-wide KPIs, trajectory distribution, organ reserves, live alerts |
| **👤 Patient Detail** | Individual patient deep-dive with radar charts, vital trends, contradiction alerts |
| **❤️ Organ Scores** | MORS heatmap, gauge charts, score distributions across the cohort |
| **⚠️ Contradictions** | NLP-detected discrepancies with severity filtering and risk analysis |
| **📂 Upload Reports** | Upload doctor notes, lab reports, prescriptions for NLP analysis |
| **🔬 Ablation Study** | Module contribution analysis with LightGBM training at 4 stages |

**Design Features:**
- Glassmorphism UI with animated gradients and staggered card transitions
- Sound effects on every interaction (send.wav on buttons, click.wav on navigation)
- Custom logo branding with favicon
- JetBrains Mono typography for data values
- Responsive layout with premium Plotly charts

---

## 🏗️ Project Structure

```
ICTS/
├── assets/              # Logo, branding assets
│   └── logoo.png        # Project logo
├── sounds/              # UI sound effects (click, send, received)
├── src/icts/
│   ├── domain/          # Core data models (Patient, Lab, Vital, Note, Score)
│   ├── data/            # Loading, preprocessing, validation, synthetic generation
│   ├── modules/
│   │   ├── trajectory/  # Module A: Timeline builder + temporal features
│   │   ├── organ_scores/# Module B: MORS (Cardiac, Respiratory, Renal, Inflammatory, GRI)
│   │   └── contradiction/ # Module C: NLP claim extraction + trend comparison
│   ├── prediction/      # Feature assembly, LightGBM models, SHAP, ablation
│   ├── api/             # FastAPI REST endpoints
│   └── dashboard/       # Streamlit interactive dashboard
│       ├── app.py       # Main entry point
│       ├── components/  # Theme, charts, sound effects
│       └── pages/       # Overview, Patient Detail, Organ Scores, Contradictions, Upload, Ablation
├── tests/               # pytest test suite
├── data/                # Input data (raw, processed, synthetic)
├── models/              # Trained model artifacts
├── reports/             # Predictions, ablation results, figures
├── demo/                # Google AI Studio demo app (React/TypeScript)
├── .streamlit/          # Streamlit configuration
├── run_pipeline.py      # Single-command pipeline runner
├── pyproject.toml       # Poetry project configuration
├── Dockerfile           # Container configuration
├── docker-compose.yml   # Multi-service orchestration
└── .env.example         # Environment variable template
```

---

## 🧪 Testing

```bash
# Run all tests
poetry run pytest tests/ -v

# Run with coverage
poetry run pytest --cov=src/icts --cov-report=term-missing
```

---

## 🐳 Docker

```bash
# Build and start all services
docker-compose up --build

# API: http://localhost:8000/docs
# Dashboard: http://localhost:8501
```

---

## 👥 Team

Built for the **ACUHIT Hackathon 2026** — Acıbadem University Future of Health Technologies  
(Kerem Aydınlar Health Technology & Innovation Awards)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
