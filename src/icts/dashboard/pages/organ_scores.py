"""
Organ Scores Page — MORS heatmap, distribution, and trend analysis.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd
import numpy as np

from icts.dashboard.components.theme import (
    COLORS, render_kpi_card, render_score_bar, render_stat_row,
)
from icts.dashboard.components.charts import (
    create_heatmap, create_bar_chart, create_gauge_chart, create_donut_chart,
)
from icts.dashboard.components.sound import play_received


def render_organ_scores() -> None:
    """Render the organ scores page."""
    data = st.session_state.data
    patients = data["patients"]
    mors = data["mors_features"]

    # ── Header ────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in">
            <div class="page-header">Multi-Organ Reserve Scores</div>
            <div class="page-subtitle">
                Dynamic organ reserve intelligence — scoring cardiac, respiratory, renal, and inflammatory systems with literature-grounded metrics and weighted harmonic mean fusion.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    play_received()

    # ── GRI Hero ──────────────────────────────────────────────────
    g1, g2, g3 = st.columns([1, 2, 1])
    with g2:
        gri_avg = mors["gri_score"].mean() if "gri_score" in mors.columns else 50
        fig = create_gauge_chart(gri_avg, "🧠 Global Reserve Index — Population Average")
        st.plotly_chart(fig, use_container_width=True)

    # ── System Gauges ─────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(4)
    systems = [
        ("❤️ Cardiac", "cardiac_score", "pink"),
        ("🌡️ Respiratory", "respiratory_score", "cyan"),
        ("🧪 Renal", "renal_score", "purple"),
        ("🔥 Inflammatory", "inflammatory_score", "orange"),
    ]

    for idx, (col, (name, score_col, color)) in enumerate(zip(cols, systems)):
        with col:
            avg = mors[score_col].mean() if score_col in mors.columns else 50
            low = (mors[score_col] < 40).sum() if score_col in mors.columns else 0
            st.markdown(
                render_kpi_card(name, f"{avg:.0f}", color,
                                f"⚠ {low} patients < 40" if low > 0 else "✓ All healthy",
                                low == 0, delay=idx + 1),
                unsafe_allow_html=True,
            )

    # ── Heatmap ───────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card fade-in-d2">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">🗺️ Patient × Organ System Heatmap</div>', unsafe_allow_html=True)

    score_cols = [c for c in ["cardiac_score", "respiratory_score", "renal_score", "inflammatory_score", "gri_score"] if c in mors.columns]
    if score_cols:
        display_mors = mors.sort_values("gri_score" if "gri_score" in mors.columns else score_cols[0]).head(30)

        z_data = display_mors[score_cols].values.tolist()
        x_labels = [c.replace("_score", "").title() for c in score_cols]
        y_labels = display_mors["patient_id"].tolist()

        fig = create_heatmap(
            z=z_data,
            x_labels=x_labels,
            y_labels=y_labels,
            title="",
            colorscale=[
                [0, "#ff4757"],
                [0.3, "#ff9f43"],
                [0.5, "#ffd32a"],
                [0.7, "#4f8cff"],
                [1, "#00e68a"],
            ],
        )
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Charts Row ────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        st.markdown(f'<div class="glass-card fade-in-d3">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🎯 Weakest System Distribution</div>', unsafe_allow_html=True)
        if "weakest_system" in mors.columns:
            weakest = mors["weakest_system"].value_counts()
            fig = create_donut_chart(
                labels=weakest.index.tolist(),
                values=weakest.values.tolist(),
                title="",
                colors=["#ff4757", "#ff9f43", "#4f8cff", "#7c5cff"],
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="glass-card fade-in-d4">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">📊 Average Score Comparison</div>', unsafe_allow_html=True)
        avgs = []
        names = []
        colors_list = []
        for name, col in [("Cardiac", "cardiac_score"), ("Respiratory", "respiratory_score"), ("Renal", "renal_score"), ("Inflammatory", "inflammatory_score")]:
            if col in mors.columns:
                names.append(name)
                avgs.append(mors[col].mean())
                colors_list.append({"Cardiac": "#ff5c93", "Respiratory": "#00d4ff", "Renal": "#7c5cff", "Inflammatory": "#ff9f43"}[name])

        if names:
            fig = create_bar_chart(names, avgs, "", colors_list)
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Statistics ────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">📋 Detailed Statistics</div>', unsafe_allow_html=True)

    if score_cols:
        stats_df = mors[score_cols].describe().round(1)
        stats_df.columns = [c.replace("_score", "").title() for c in score_cols]
        st.dataframe(stats_df, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
