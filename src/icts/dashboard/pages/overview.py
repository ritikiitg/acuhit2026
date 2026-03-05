"""
Overview Page — System-wide KPIs, cohort distribution, and summary stats.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd
import numpy as np

from icts.dashboard.components.theme import (
    COLORS, render_kpi_card, render_glass_card, render_badge,
    render_alert_card, render_stat_row,
)
from icts.dashboard.components.charts import (
    create_donut_chart, create_bar_chart, create_gauge_chart,
)
from icts.dashboard.components.sound import play_received


def render_overview() -> None:
    """Render the overview page."""
    data = st.session_state.data
    patients = data["patients"]
    mors = data["mors_features"]
    ccd = data["ccd_features"]
    alerts = data["alerts"]

    # ── Header ────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in">
            <div class="page-header">System Overview</div>
            <div class="page-subtitle">
                Real-time intelligence across <strong>{len(patients)}</strong> ICU patients — powered by
                trajectory analysis, organ reserve scoring, and clinical contradiction detection.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    play_received()

    # ── KPI Row ───────────────────────────────────────────────────
    k1, k2, k3, k4, k5 = st.columns(5)

    avg_gri = mors["gri_score"].mean() if "gri_score" in mors.columns else 0
    n_alerts = len(alerts)
    n_critical = sum(1 for a in alerts if a["severity"] == "critical")
    n_high = sum(1 for a in alerts if a["severity"] == "high")
    n_worsening = sum(1 for _, r in patients.iterrows() if r.get("trajectory") == "worsening")
    n_improving = sum(1 for _, r in patients.iterrows() if r.get("trajectory") == "improving")

    with k1:
        st.markdown(render_kpi_card("Total Patients", str(len(patients)), "blue", delay=0), unsafe_allow_html=True)
    with k2:
        st.markdown(render_kpi_card("Avg GRI Score", f"{avg_gri:.1f}", "purple",
                                    "Healthy ≥70" if avg_gri >= 70 else "Monitoring", avg_gri >= 70, delay=1), unsafe_allow_html=True)
    with k3:
        st.markdown(render_kpi_card("Contradictions", str(n_alerts), "orange", delay=2), unsafe_allow_html=True)
    with k4:
        st.markdown(render_kpi_card("Critical Alerts", str(n_critical + n_high), "pink",
                                    f"{n_critical} critical, {n_high} high", False, delay=3), unsafe_allow_html=True)
    with k5:
        st.markdown(render_kpi_card("Improving", str(n_improving), "green",
                                    f"{n_improving/len(patients)*100:.0f}% of cohort", True, delay=4), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts Row ────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f'<div class="glass-card fade-in-d1">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🎯 Patient Trajectory Distribution</div>', unsafe_allow_html=True)
        if "trajectory" in patients.columns:
            traj_counts = patients["trajectory"].value_counts()
            fig = create_donut_chart(
                labels=traj_counts.index.tolist(),
                values=traj_counts.values.tolist(),
                title="",
                colors=["#00e68a", "#4f8cff", "#ff4757", "#ff9f43"],
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="glass-card fade-in-d2">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🧠 Global Reserve Index</div>', unsafe_allow_html=True)
        fig = create_gauge_chart(avg_gri, "Population Average GRI")
        st.plotly_chart(fig, use_container_width=True)

        if "trajectory" in patients.columns and "gri_score" in mors.columns:
            merged = patients[["patient_id", "trajectory"]].merge(
                mors[["patient_id", "gri_score"]], on="patient_id"
            )
            avg_by_traj = merged.groupby("trajectory")["gri_score"].mean().sort_values()
            fig2 = create_bar_chart(
                avg_by_traj.index.tolist(),
                avg_by_traj.values.tolist(),
                title="GRI by Trajectory Type",
                colors=[
                    "#ff4757" if t == "worsening" else "#4f8cff" if t == "stable"
                    else "#00e68a" if t == "improving" else "#ff9f43"
                    for t in avg_by_traj.index
                ],
            )
            st.plotly_chart(fig2, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Organ Scores Summary ──────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card fade-in-d3">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">❤️ Organ System Reserve Overview</div>', unsafe_allow_html=True)

    organ_cols = st.columns(4)
    systems = [
        ("❤️ Cardiac", "cardiac_score", "pink"),
        ("🌡️ Respiratory", "respiratory_score", "cyan"),
        ("🧪 Renal", "renal_score", "purple"),
        ("🔥 Inflammatory", "inflammatory_score", "orange"),
    ]

    for idx, (col, (name, score_col, color)) in enumerate(zip(organ_cols, systems)):
        with col:
            avg = mors[score_col].mean() if score_col in mors.columns else 0
            low_count = (mors[score_col] < 40).sum() if score_col in mors.columns else 0
            st.markdown(
                render_kpi_card(
                    name, f"{avg:.0f}",
                    color,
                    f"⚠ {low_count} critical" if low_count > 0 else "✓ All stable",
                    low_count == 0,
                    delay=idx + 1,
                ),
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Recent Alerts ─────────────────────────────────────────────
    if alerts:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f'<div class="glass-card fade-in-d4">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🚨 Recent Contradiction Alerts</div>', unsafe_allow_html=True)

        # Show top 5 most severe
        sorted_alerts = sorted(
            alerts,
            key=lambda a: {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(a["severity"], 0),
            reverse=True,
        )[:5]

        for alert in sorted_alerts:
            st.markdown(
                render_alert_card(
                    alert["severity"],
                    f"{alert['note_assessment']} assessment",
                    f"Objective trend: {alert['objective_trend']}",
                    alert["risk_uplift"],
                    patient_id=alert["patient_id"],
                ),
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Quick Stats ───────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">📋 Cohort Summary</div>', unsafe_allow_html=True)
        avg_age = patients["age"].mean() if "age" in patients.columns else 0
        avg_los = patients["los_days"].mean() if "los_days" in patients.columns else 0
        st.markdown(render_stat_row("Average Age", f"{avg_age:.0f} yrs", "👤"), unsafe_allow_html=True)
        st.markdown(render_stat_row("Average LOS", f"{avg_los:.1f} days", "🏥"), unsafe_allow_html=True)
        st.markdown(render_stat_row("Worsening Patients", str(n_worsening), "📉", COLORS['accent_red']), unsafe_allow_html=True)
        st.markdown(render_stat_row("Total Contradiction Alerts", str(n_alerts), "⚠️", COLORS['accent_orange']), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🧩 Module Health</div>', unsafe_allow_html=True)
        st.markdown(render_stat_row("Trajectory Engine", "✅ Active", "⏱️", COLORS['accent_green']), unsafe_allow_html=True)
        st.markdown(render_stat_row("MORS Scorer", "✅ Active", "❤️", COLORS['accent_green']), unsafe_allow_html=True)
        st.markdown(render_stat_row("Contradiction Detector", "✅ Active", "⚠️", COLORS['accent_green']), unsafe_allow_html=True)
        st.markdown(render_stat_row("Feature Assembler", "✅ Active", "🧩", COLORS['accent_green']), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
