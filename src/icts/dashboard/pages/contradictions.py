"""
Contradictions Page — Clinical contradiction feed, severity breakdown, and risk analysis.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd

from icts.dashboard.components.theme import (
    COLORS, render_kpi_card, render_alert_card, render_badge,
)
from icts.dashboard.components.charts import create_donut_chart, create_bar_chart
from icts.dashboard.components.sound import play_received


def render_contradictions() -> None:
    """Render the contradictions page."""
    data = st.session_state.data
    patients = data["patients"]
    ccd = data["ccd_features"]
    alerts = data["alerts"]

    # ── Header ────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in">
            <div class="page-header">Clinical Contradiction Detector</div>
            <div class="page-subtitle">
                NLP-powered analysis comparing clinical note claims against objective patient data —
                detecting discrepancies that may indicate unrecognized risk.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not alerts:
        st.markdown(
            f"""
            <div class="glass-card fade-in" style="text-align: center; padding: 56px;">
                <span style="font-size: 3.5rem; filter: drop-shadow(0 0 12px rgba(0,230,138,0.5));">✅</span>
                <div style="color: {COLORS['accent_green']}; font-size: 1.4rem; font-weight: 800; margin-top: 14px;">
                    No Contradictions Detected
                </div>
                <div style="color: {COLORS['text_muted']}; margin-top: 10px; font-size: 0.92rem;">
                    All clinical notes are fully consistent with objective data across every patient.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    play_received()

    # ── KPI Row ───────────────────────────────────────────────────
    severity_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    for a in alerts:
        severity_counts[a["severity"]] = severity_counts.get(a["severity"], 0) + 1

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.markdown(render_kpi_card("Total Alerts", str(len(alerts)), "orange", delay=0), unsafe_allow_html=True)
    with k2:
        st.markdown(render_kpi_card("🚨 Critical", str(severity_counts["critical"]), "pink", delay=1), unsafe_allow_html=True)
    with k3:
        st.markdown(render_kpi_card("🔴 High", str(severity_counts["high"]), "pink", delay=2), unsafe_allow_html=True)
    with k4:
        st.markdown(render_kpi_card("⚠️ Medium", str(severity_counts["medium"]), "orange", delay=3), unsafe_allow_html=True)
    with k5:
        avg_uplift = sum(a["risk_uplift"] for a in alerts) / len(alerts)
        st.markdown(render_kpi_card("Avg Risk Uplift", f"+{avg_uplift:.0%}", "pink",
                                    "Added risk per contradiction", False, delay=4), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts Row ────────────────────────────────────────────────
    c1, c2 = st.columns(2)

    with c1:
        st.markdown(f'<div class="glass-card fade-in-d1">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🎯 Severity Distribution</div>', unsafe_allow_html=True)
        fig = create_donut_chart(
            labels=list(severity_counts.keys()),
            values=list(severity_counts.values()),
            title="",
            colors=["#4f8cff", "#ff9f43", "#ff5c93", "#ff4757"],
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown(f'<div class="glass-card fade-in-d2">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">👤 Most Affected Patients</div>', unsafe_allow_html=True)
        patient_counts = {}
        for a in alerts:
            patient_counts[a["patient_id"]] = patient_counts.get(a["patient_id"], 0) + 1
        top_patients = sorted(patient_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        if top_patients:
            fig = create_bar_chart(
                [p[0] for p in top_patients],
                [p[1] for p in top_patients],
                "",
                horizontal=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── CCD Feature Summary ───────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card fade-in-d3">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">📊 Contradiction Feature Matrix</div>', unsafe_allow_html=True)

    if "n_claims" in ccd.columns:
        summary_cols = ["n_claims", "n_contradictions", "contradiction_ratio", "max_risk_uplift", "n_hedged_claims"]
        available = [c for c in summary_cols if c in ccd.columns]
        if available:
            st.dataframe(
                ccd[["patient_id"] + available].sort_values("n_contradictions", ascending=False).head(20),
                use_container_width=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Alert Feed ────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card fade-in-d4">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">🔔 Live Alert Feed</div>', unsafe_allow_html=True)

    severity_filter = st.multiselect(
        "Filter by severity",
        options=["critical", "high", "medium", "low"],
        default=["critical", "high", "medium"],
        key="severity_filter",
    )

    filtered = [a for a in alerts if a["severity"] in severity_filter]
    sorted_alerts = sorted(
        filtered,
        key=lambda a: {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(a["severity"], 0),
        reverse=True,
    )

    for alert in sorted_alerts[:20]:
        st.markdown(
            render_alert_card(
                alert["severity"],
                f"Note assessment: {alert['note_assessment']}",
                f"Objective trend: {alert['objective_trend']}",
                alert["risk_uplift"],
                patient_id=alert["patient_id"],
            ),
            unsafe_allow_html=True,
        )

    if len(sorted_alerts) > 20:
        st.markdown(
            f'<div style="text-align: center; color: {COLORS["text_muted"]}; padding: 20px; font-size: 0.85rem;">Showing 20 of {len(sorted_alerts)} alerts</div>',
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)
