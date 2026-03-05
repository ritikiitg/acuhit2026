"""
Ablation Study Page — Module contribution analysis and feature importance.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from icts.dashboard.components.theme import COLORS, render_kpi_card, render_glass_card, render_stat_row
from icts.dashboard.components.charts import create_bar_chart, create_donut_chart
from icts.dashboard.components.sound import play_send, play_received


def render_ablation() -> None:
    """Render the ablation study page."""
    data = st.session_state.data
    features = data["features"]

    # ── Header ────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in">
            <div class="page-header">Ablation Study & Model Insights</div>
            <div class="page-subtitle">
                Quantifying each module's contribution to prediction performance —
                demonstrating that every ICTS component adds measurable clinical value.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Run Ablation Button ───────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in-d1" style="margin-bottom: 20px;">
        """,
        unsafe_allow_html=True,
    )
    if st.button("🚀 Run Ablation Study", type="primary", use_container_width=False):
        play_send()
        with st.spinner("🧪 Training LightGBM at 4 ablation stages — Baseline → +Trajectory → +MORS → Full ICTS..."):
            _run_ablation(data)
        play_received()
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Results ───────────────────────────────────────────────────
    if "ablation_results" in st.session_state:
        results = st.session_state.ablation_results
        _display_ablation_results(results)
    else:
        _display_feature_analysis(features)


def _run_ablation(data: dict) -> None:
    """Run the ablation study and store results."""
    from icts.prediction.ablation import AblationRunner
    from icts.prediction.features import FeatureAssembler

    features = data["features"]
    patients = data["patients"]

    targets = patients[["patient_id", "trajectory", "los_days"]].copy()

    assembler = FeatureAssembler()
    feature_names = assembler.get_feature_names(features)

    ablation = AblationRunner(seed=42)
    results = ablation.run(features, targets)

    st.session_state.ablation_results = results


def _display_ablation_results(results: pd.DataFrame) -> None:
    """Display ablation study results."""

    # ── Accuracy Comparison ───────────────────────────────────────
    st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">🎯 Prognosis Accuracy by Stage</div>', unsafe_allow_html=True)

    if "prognosis_cv_accuracy_mean" in results.columns:
        fig = create_bar_chart(
            categories=results["stage"].tolist(),
            values=results["prognosis_cv_accuracy_mean"].tolist(),
            title="",
            colors=["#5c6bc0", "#4f8cff", "#7c5cff", "#00e68a"],
        )
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── LOS MAE Comparison ────────────────────────────────────────
    st.markdown(f'<div class="glass-card fade-in-d1">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">⏱️ Length of Stay MAE by Stage</div>', unsafe_allow_html=True)

    if "los_cv_mae_mean" in results.columns:
        fig = create_bar_chart(
            categories=results["stage"].tolist(),
            values=results["los_cv_mae_mean"].tolist(),
            title="",
            colors=["#ff5c93", "#ff9f43", "#4f8cff", "#00e68a"],
        )
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Results Table ─────────────────────────────────────────────
    st.markdown(f'<div class="glass-card fade-in-d2">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">📋 Detailed Results</div>', unsafe_allow_html=True)
    st.dataframe(results, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


def _display_feature_analysis(features: pd.DataFrame) -> None:
    """Display feature analysis without running full ablation."""

    # ── Feature Counts by Module ──────────────────────────────────
    st.markdown(f'<div class="glass-card fade-in-d1">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">🧩 Feature Distribution by Module</div>', unsafe_allow_html=True)

    from icts.prediction.explainer import SHAPExplainer
    explainer = SHAPExplainer()

    module_counts = {"trajectory": 0, "organ_scores": 0, "contradiction_detector": 0, "static": 0, "other": 0}
    exclude = {"patient_id", "los_days", "trajectory", "discharge_status"}
    for col in features.columns:
        if col in exclude:
            continue
        module = explainer._classify_feature_module(col)
        module_counts[module] = module_counts.get(module, 0) + 1

    module_counts = {k: v for k, v in module_counts.items() if v > 0}

    col1, col2 = st.columns(2)

    with col1:
        fig = create_donut_chart(
            labels=[k.replace("_", " ").title() for k in module_counts.keys()],
            values=list(module_counts.values()),
            title="Feature Count by Module",
            colors=["#4f8cff", "#7c5cff", "#ff5c93", "#00e68a", "#ff9f43"],
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = create_bar_chart(
            categories=[k.replace("_", " ").title() for k in module_counts.keys()],
            values=list(module_counts.values()),
            title="Features per Module",
            colors=["#4f8cff", "#7c5cff", "#ff5c93", "#00e68a", "#ff9f43"],
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # ── KPI Summary ───────────────────────────────────────────────
    total_features = sum(module_counts.values())
    cols = st.columns(4)
    kpis = [
        ("Total Features", str(total_features), "blue", 1),
        ("Trajectory", str(module_counts.get("trajectory", 0)), "purple", 2),
        ("MORS", str(module_counts.get("organ_scores", 0)), "green", 3),
        ("CCD", str(module_counts.get("contradiction_detector", 0)), "pink", 4),
    ]
    for col, (label, val, color, delay) in zip(cols, kpis):
        with col:
            st.markdown(render_kpi_card(label, val, color, delay=delay), unsafe_allow_html=True)

    # ── Instruction CTA ──────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="glass-card fade-in" style="text-align: center; padding: 40px;">
            <span style="font-size: 2.5rem; filter: drop-shadow(0 0 10px rgba(0,212,255,0.4));">🧪</span>
            <div style="color: {COLORS['accent_cyan']}; font-weight: 700; margin-top: 12px; font-size: 1.15rem;">
                Click "Run Ablation Study" above to train models and see performance comparisons
            </div>
            <div style="color: {COLORS['text_muted']}; margin-top: 10px; font-size: 0.88rem; line-height: 1.6;">
                Trains LightGBM at 4 stages: <span style="color: {COLORS['text_secondary']};">Baseline → +Trajectory → +MORS → Full ICTS</span>
                <br>Each stage adds one module's features to measure its impact on predictions.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
