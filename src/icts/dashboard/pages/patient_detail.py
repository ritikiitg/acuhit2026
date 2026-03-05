"""
Patient Detail Page — Deep dive into a single patient's clinical trajectory.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd
import numpy as np

from icts.dashboard.components.theme import (
    COLORS, render_kpi_card, render_alert_card, render_badge,
    render_score_bar, render_stat_row, DIRECTION_COLORS,
)
from icts.dashboard.components.charts import (
    create_radar_chart, create_timeline_chart, create_gauge_chart,
)
from icts.dashboard.components.sound import play_click


def render_patient_detail() -> None:
    """Render the patient detail page."""
    data = st.session_state.data
    patients = data["patients"]
    mors = data["mors_features"]
    ccd = data["ccd_features"]
    alerts = data["alerts"]
    traj = data["traj_features"]
    labs = data["labs"]
    vitals = data["vitals"]

    # ── Header ────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in">
            <div class="page-header">Patient Detail</div>
            <div class="page-subtitle">
                Select a patient to explore their clinical trajectory, organ reserve profile, and contradiction alerts.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Patient Selector ──────────────────────────────────────────
    patient_ids = patients["patient_id"].tolist()
    selected = st.selectbox("Select Patient", patient_ids, label_visibility="collapsed")

    patient = patients[patients["patient_id"] == selected].iloc[0]
    patient_mors = mors[mors["patient_id"] == selected]
    patient_ccd = ccd[ccd["patient_id"] == selected]
    patient_traj = traj[traj["patient_id"] == selected]
    patient_alerts = [a for a in alerts if a["patient_id"] == selected]
    patient_labs = labs[labs["patient_id"] == selected]
    patient_vitals = vitals[vitals["patient_id"] == selected]

    trajectory = patient.get("trajectory", "unknown")
    traj_color = DIRECTION_COLORS.get(trajectory, COLORS["accent_blue"])

    # ── Demographics Card ─────────────────────────────────────────
    traj_icon = {"improving": "📈", "stable": "➡️", "worsening": "📉"}.get(trajectory, "❓")
    gri_val = patient_mors.iloc[0].get("gri_score", 50) if not patient_mors.empty else 50

    st.markdown(
        f"""
        <div class="glass-card fade-in" style="border-left: 4px solid {traj_color};">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 16px;">
                <div>
                    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
                        <span style="font-size: 1.5rem; font-weight: 800; color: {COLORS['text_primary']}; font-family: 'JetBrains Mono', monospace;">
                            {selected}
                        </span>
                        <span class="badge {trajectory}">{traj_icon} {trajectory}</span>
                    </div>
                    <div style="color: {COLORS['text_secondary']}; font-size: 0.88rem; display: flex; gap: 16px; flex-wrap: wrap;">
                        <span>👤 Age: <strong>{patient.get('age', 'N/A')}</strong></span>
                        <span>⚧ Gender: <strong>{patient.get('gender', 'N/A')}</strong></span>
                        <span>🏥 Admission: <strong>{patient.get('admission_type', 'N/A')}</strong></span>
                        <span>📅 LOS: <strong>{patient.get('los_days', 'N/A')} days</strong></span>
                    </div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 0.68rem; color: {COLORS['text_muted']}; text-transform: uppercase; letter-spacing: 2px; margin-bottom: 4px;">GRI Score</div>
                    <div style="font-size: 2rem; font-weight: 900; font-family: 'JetBrains Mono', monospace; color: {'#00e68a' if gri_val >= 70 else '#ff9f43' if gri_val >= 40 else '#ff4757'};">
                        {gri_val:.0f}
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Scores Row ────────────────────────────────────────────────
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(f'<div class="glass-card fade-in-d1">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🎯 Organ Reserve Profile</div>', unsafe_allow_html=True)
        if not patient_mors.empty:
            row = patient_mors.iloc[0]
            categories = ["Cardiac", "Respiratory", "Renal", "Inflammatory"]
            values = [
                row.get("cardiac_score", 50),
                row.get("respiratory_score", 50),
                row.get("renal_score", 50),
                row.get("inflammatory_score", 50),
            ]
            fig = create_radar_chart(categories, values, title="")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="glass-card fade-in-d2">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">📊 Organ Score Breakdown</div>', unsafe_allow_html=True)
        if not patient_mors.empty:
            row = patient_mors.iloc[0]
            for system, name, emoji in [
                ("cardiac", "Cardiac", "❤️"),
                ("respiratory", "Respiratory", "🌡️"),
                ("renal", "Renal", "🧪"),
                ("inflammatory", "Inflammatory", "🔥"),
            ]:
                score = row.get(f"{system}_score", 50)
                direction = row.get(f"{system}_direction", "stable")
                score_color = COLORS['accent_green'] if score >= 70 else COLORS['accent_orange'] if score >= 40 else COLORS['accent_red']
                st.markdown(
                    f"""
                    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px; padding: 8px 0;">
                        <span style="width: 130px; color: {COLORS['text_secondary']}; font-size: 0.88rem;">
                            {emoji} {name}
                        </span>
                        <div style="flex: 1;">{render_score_bar(score)}</div>
                        <span style="width: 42px; text-align: right; font-weight: 800; color: {score_color}; font-family: 'JetBrains Mono', monospace;">
                            {score:.0f}
                        </span>
                        <span class="badge {direction}" style="min-width: 85px; text-align: center; font-size: 0.62rem;">
                            {direction}
                        </span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # GRI Gauge
            fig = create_gauge_chart(gri_val, "Global Reserve Index")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Lab Trends ────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<div class="glass-card fade-in-d3">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">🔬 Lab Value Trends</div>', unsafe_allow_html=True)

    if not patient_labs.empty and "test_name" in patient_labs.columns:
        test_names = patient_labs["test_name"].unique().tolist()
        selected_test = st.selectbox("Select Lab Test", test_names[:8], key="lab_test")

        test_data = patient_labs[patient_labs["test_name"] == selected_test].sort_values("timestamp")
        if not test_data.empty:
            fig = create_timeline_chart(
                timestamps=test_data["timestamp"].tolist(),
                values=test_data["value"].tolist(),
                title=f"{selected_test.replace('_', ' ').title()} Trend",
                y_label=selected_test,
                color="#4f8cff",
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.markdown(f'<div style="color: {COLORS["text_muted"]}; padding: 20px; text-align: center;">No lab data available</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Vital Signs ───────────────────────────────────────────────
    st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">💓 Vital Sign Trends</div>', unsafe_allow_html=True)

    if not patient_vitals.empty and "vital_type" in patient_vitals.columns:
        vital_types = patient_vitals["vital_type"].unique().tolist()
        selected_vital = st.selectbox("Select Vital", vital_types[:6], key="vital_type")

        vital_data = patient_vitals[patient_vitals["vital_type"] == selected_vital].sort_values("timestamp")
        if not vital_data.empty:
            fig = create_timeline_chart(
                timestamps=vital_data["timestamp"].tolist(),
                values=vital_data["value"].tolist(),
                title=f"{selected_vital.replace('_', ' ').title()} Trend",
                y_label=selected_vital,
                color="#00d4ff",
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.markdown(f'<div style="color: {COLORS["text_muted"]}; padding: 20px; text-align: center;">No vitals data available</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Trajectory Features ───────────────────────────────────────
    if not patient_traj.empty:
        st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">⏱️ Temporal Intelligence</div>', unsafe_allow_html=True)

        t = patient_traj.iloc[0]
        t_cols = st.columns(4)
        meta = [
            ("Events/Hour", f"{t.get('events_per_hour', 0):.2f}", "blue", 1),
            ("Total Events", f"{int(t.get('total_events', 0))}", "purple", 2),
            ("Velocity Ratio", f"{t.get('velocity_ratio', 1):.2f}", "green" if t.get("velocity_ratio", 1) <= 1.2 else "pink", 3),
            ("Accelerating", "Yes ⚡" if t.get("is_accelerating", False) else "No ✓", "pink" if t.get("is_accelerating", False) else "green", 4),
        ]
        for col, (label, val, color, delay) in zip(t_cols, meta):
            with col:
                st.markdown(render_kpi_card(label, val, color, delay=delay), unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # ── Contradiction Alerts ──────────────────────────────────────
    if patient_alerts:
        st.markdown(f'<div class="glass-card fade-in">', unsafe_allow_html=True)
        st.markdown(
            f'<div class="section-header">🚨 Contradiction Alerts <span class="badge critical" style="margin-left: 8px;">{len(patient_alerts)}</span></div>',
            unsafe_allow_html=True,
        )
        for alert in patient_alerts:
            st.markdown(
                render_alert_card(
                    alert["severity"],
                    f"Note: {alert['note_assessment']}",
                    f"Data: {alert['objective_trend']}",
                    alert["risk_uplift"],
                ),
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown(
            f"""
            <div class="glass-card fade-in" style="text-align: center; padding: 36px;">
                <span style="font-size: 2.5rem; filter: drop-shadow(0 0 8px rgba(0,230,138,0.5));">✅</span>
                <div style="color: {COLORS['accent_green']}; font-weight: 700; margin-top: 10px; font-size: 1.1rem;">
                    No Contradictions Detected
                </div>
                <div style="color: {COLORS['text_muted']}; font-size: 0.85rem; margin-top: 4px;">
                    Clinical notes are consistent with objective data.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
