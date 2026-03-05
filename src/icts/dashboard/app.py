"""
ICTS Dashboard — Main Application Entry Point.

Premium dark-themed multi-page Streamlit application with
logoo.png branding, send.wav on buttons, and upload reports.
"""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

# ── Logo as base64 for favicon + sidebar ──────────────────────
def _get_logo_base64() -> str:
    """Read logoo.png and return base64-encoded string."""
    project_root = Path(__file__).resolve().parent.parent.parent.parent
    # Check assets/ dir first, then root
    for subpath in ["assets/logoo.png", "logoo.png"]:
        candidate = project_root / subpath
        if candidate.exists():
            with open(candidate, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    # Fallback to cwd
    for subpath in ["assets/logoo.png", "logoo.png"]:
        candidate = Path.cwd() / subpath
        if candidate.exists():
            with open(candidate, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return ""

LOGO_B64 = _get_logo_base64()

# Page config must be the FIRST Streamlit call
st.set_page_config(
    page_title="ICTS",
    page_icon="logoo.png" if Path("logoo.png").exists() else "🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

from icts.dashboard.components.theme import inject_custom_css, COLORS
from icts.dashboard.components.sound import inject_sound_players, play_received
from icts.dashboard.pages.overview import render_overview
from icts.dashboard.pages.patient_detail import render_patient_detail
from icts.dashboard.pages.organ_scores import render_organ_scores
from icts.dashboard.pages.contradictions import render_contradictions
from icts.dashboard.pages.ablation import render_ablation
from icts.dashboard.pages.upload import render_upload


def main() -> None:
    """Main dashboard entry point."""
    # Inject theme & sounds
    inject_custom_css()
    inject_sound_players()

    # Load data into session state
    _ensure_data_loaded()

    # ── Sidebar Navigation ─────────────────────────────────────────
    with st.sidebar:
        # Logo from logoo.png
        if LOGO_B64:
            st.markdown(
                f"""
                <div style="text-align: center; padding: 24px 0 8px;">
                    <img src="data:image/png;base64,{LOGO_B64}"
                         alt="ICTS Logo"
                         style="width: 80px; height: 80px; object-fit: contain;
                                filter: drop-shadow(0 0 16px rgba(0,212,255,0.3));
                                border-radius: 50%;" />
                    <div style="
                        font-size: 1.6rem;
                        font-weight: 900;
                        background: {COLORS['gradient_2']};
                        -webkit-background-clip: text;
                        -webkit-text-fill-color: transparent;
                        letter-spacing: 3px;
                        margin-top: 8px;
                    ">ICTS</div>
                    <div style="
                        color: {COLORS['text_muted']};
                        font-size: 0.68rem;
                        letter-spacing: 2.5px;
                        text-transform: uppercase;
                        margin-top: 4px;
                    ">Intelligent Clinical Trajectory System</div>
                </div>
                <hr style="border-color: {COLORS['border']}; margin: 16px 0;">
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div style="text-align: center; padding: 24px 0 8px;">
                    <div style="
                        font-size: 1.6rem;
                        font-weight: 900;
                        background: {COLORS['gradient_2']};
                        -webkit-background-clip: text;
                        -webkit-text-fill-color: transparent;
                        letter-spacing: 3px;
                    ">ICTS</div>
                    <div style="
                        color: {COLORS['text_muted']};
                        font-size: 0.68rem;
                        letter-spacing: 2.5px;
                        text-transform: uppercase;
                        margin-top: 4px;
                    ">Intelligent Clinical Trajectory System</div>
                </div>
                <hr style="border-color: {COLORS['border']}; margin: 16px 0;">
                """,
                unsafe_allow_html=True,
            )

        page = st.radio(
            "Navigation",
            options=[
                "📊 Overview",
                "👤 Patient Detail",
                "❤️ Organ Scores",
                "⚠️ Contradictions",
                "📂 Upload Reports",
                "🔬 Ablation Study",
            ],
            label_visibility="collapsed",
        )

        # System Status
        st.markdown(
            f"""
            <hr style="border-color: {COLORS['border']}; margin: 28px 0 16px;">
            <div style="padding: 0 8px;">
                <div style="color: {COLORS['text_muted']}; font-size: 0.65rem; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 12px; font-weight: 600;">
                    System Status
                </div>
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                    <span class="status-dot green"></span>
                    <span style="color: {COLORS['text_secondary']}; font-size: 0.8rem;">Pipeline Active</span>
                </div>
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                    <span class="status-dot green"></span>
                    <span style="color: {COLORS['text_secondary']}; font-size: 0.8rem;">All Modules Loaded</span>
                </div>
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span class="status-dot cyan"></span>
                    <span style="color: {COLORS['text_secondary']}; font-size: 0.8rem;">Synthetic Data Mode</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Footer
        st.markdown(
            f"""
            <hr style="border-color: {COLORS['border']}; margin: 28px 0 12px;">
            <div style="text-align: center; padding: 0 8px;">
                <div style="color: {COLORS['text_muted']}; font-size: 0.65rem; letter-spacing: 1px;">
                    Powered by <span style="color: {COLORS['accent_cyan']};">ICTS</span> v1.0
                </div>
                <div style="color: rgba(92, 107, 192, 0.5); font-size: 0.6rem; margin-top: 4px;">
                    ACUHIT Hackathon 2026
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Page Router ────────────────────────────────────────────────
    if "📊 Overview" in page:
        render_overview()
    elif "👤 Patient Detail" in page:
        render_patient_detail()
    elif "❤️ Organ Scores" in page:
        render_organ_scores()
    elif "⚠️ Contradictions" in page:
        render_contradictions()
    elif "📂 Upload Reports" in page:
        render_upload()
    elif "🔬 Ablation Study" in page:
        render_ablation()


@st.cache_data(ttl=3600)
def _load_pipeline_data() -> dict:
    """Run the ICTS pipeline and cache results."""
    import pandas as pd
    from icts.data.synthetic import SyntheticDataGenerator
    from icts.data.preprocessor import Preprocessor
    from icts.modules.trajectory.engine import TrajectoryEngine
    from icts.modules.organ_scores.scorer import MORSScorer
    from icts.modules.contradiction.detector import ContradictionDetector
    from icts.prediction.features import FeatureAssembler

    # Generate synthetic data
    gen = SyntheticDataGenerator(seed=42)
    datasets = gen.generate(n_patients=50)

    # Preprocess
    preprocessor = Preprocessor()
    processed = preprocessor.preprocess_all(datasets)

    # Module A
    trajectory = TrajectoryEngine()
    traj_features = trajectory.process(
        processed["patients"], processed["labs"],
        processed["vitals"], processed["notes"],
    )

    # Module B
    mors = MORSScorer()
    mors_features = mors.process(
        processed["patients"], processed["labs"], processed["vitals"],
    )

    # Module C
    ccd = ContradictionDetector()
    ccd_features = ccd.process(
        processed["patients"], processed["notes"],
        processed["labs"], processed["vitals"], mors_features,
    )

    # Assemble features
    assembler = FeatureAssembler()
    features = assembler.assemble(
        processed["patients"], traj_features, mors_features, ccd_features,
    )

    return {
        "patients": processed["patients"],
        "labs": processed["labs"],
        "vitals": processed["vitals"],
        "notes": processed["notes"],
        "timeline": trajectory.timeline,
        "traj_features": traj_features,
        "mors_features": mors_features,
        "ccd_features": ccd_features,
        "alerts": [
            {
                "patient_id": a.patient_id,
                "severity": a.severity.value,
                "note_claim": a.note_claim,
                "objective_finding": a.objective_finding,
                "risk_uplift": a.risk_uplift,
                "note_assessment": a.note_assessment.value,
                "objective_trend": a.objective_trend.value,
            }
            for a in ccd.alerts
        ],
        "features": features,
    }


def _ensure_data_loaded() -> None:
    """Load pipeline data into session state."""
    if "data" not in st.session_state:
        with st.spinner("🧠 Initializing ICTS Pipeline — generating synthetic data, computing trajectories, organ scores, and contradiction analysis..."):
            st.session_state.data = _load_pipeline_data()
            play_received()


if __name__ == "__main__":
    main()
