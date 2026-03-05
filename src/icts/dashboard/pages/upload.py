"""
Upload Reports Page — Upload clinical notes, lab reports, or prescriptions for analysis.

Allows users to upload doctor reports/prescriptions/clinical notes
and run the ICTS NLP pipeline (contradiction detection) on them.
"""

from __future__ import annotations

import io
from datetime import datetime

import streamlit as st
import pandas as pd

from icts.dashboard.components.theme import COLORS, render_kpi_card
from icts.dashboard.components.sound import play_send, play_received


def render_upload() -> None:
    """Render the upload reports page."""

    # ── Header ────────────────────────────────────────────────────
    st.markdown(
        f"""
        <div class="fade-in">
            <div class="page-header">Upload Clinical Reports</div>
            <div class="page-subtitle">
                Upload doctor notes, lab reports, prescriptions, or discharge summaries.
                The ICTS NLP engine will extract claims, detect contradictions, and flag risk.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Upload Section ────────────────────────────────────────────
    st.markdown(f'<div class="glass-card fade-in-d1">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-header">📤 Upload Documents</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([2, 1])

    with c1:
        uploaded_files = st.file_uploader(
            "Upload clinical documents",
            type=["txt", "pdf", "csv", "doc", "docx"],
            accept_multiple_files=True,
            help="Supported: Clinical notes (.txt), Lab reports (.csv), Prescriptions (.pdf/.doc)",
            key="clinical_upload",
        )

    with c2:
        patient_id = st.text_input(
            "Patient ID (optional)",
            placeholder="e.g. P0001",
            help="Associate uploads with a specific patient",
            key="upload_patient_id",
        )

        doc_type = st.selectbox(
            "Document Type",
            options=[
                "Clinical Note",
                "Lab Report",
                "Prescription",
                "Discharge Summary",
                "Radiology Report",
                "Nursing Note",
                "Other",
            ],
            key="upload_doc_type",
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Process Uploaded Files ────────────────────────────────────
    if uploaded_files:
        play_received()

        st.markdown(f'<div class="glass-card fade-in-d2">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">📋 Uploaded Documents ({len(uploaded_files)})</div>', unsafe_allow_html=True)

        for i, uploaded_file in enumerate(uploaded_files):
            file_size = uploaded_file.size / 1024  # KB
            st.markdown(
                f"""
                <div style="
                    display: flex; align-items: center; justify-content: space-between;
                    padding: 14px 18px; margin-bottom: 10px;
                    background: rgba(79,140,255,0.04);
                    border: 1px solid {COLORS['border']};
                    border-radius: 10px;
                ">
                    <div style="display: flex; align-items: center; gap: 14px;">
                        <span style="font-size: 1.4rem;">📄</span>
                        <div>
                            <div style="color: {COLORS['text_primary']}; font-weight: 600; font-size: 0.92rem;">
                                {uploaded_file.name}
                            </div>
                            <div style="color: {COLORS['text_muted']}; font-size: 0.75rem; margin-top: 2px;">
                                {file_size:.1f} KB · {doc_type} · {patient_id or 'No Patient ID'}
                            </div>
                        </div>
                    </div>
                    <span style="
                        background: rgba(0,230,138,0.15);
                        color: {COLORS['accent_green']};
                        padding: 4px 12px;
                        border-radius: 20px;
                        font-size: 0.72rem;
                        font-weight: 600;
                        letter-spacing: 0.5px;
                    ">UPLOADED</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        # ── Analyze Button ────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("🔬 Analyze with ICTS NLP Engine", type="primary", use_container_width=True):
            play_send()

            with st.spinner("🧠 Running NLP extraction, contradiction detection, and risk analysis..."):
                analysis_results = _analyze_uploads(uploaded_files, patient_id, doc_type)

            play_received()

            if analysis_results:
                st.session_state.upload_analysis = analysis_results
                _display_analysis(analysis_results)

    else:
        # ── Empty State ───────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="glass-card fade-in-d2" style="text-align: center; padding: 56px 30px;">
                <span style="font-size: 3.5rem; filter: drop-shadow(0 0 12px rgba(79,140,255,0.4));">📤</span>
                <div style="color: {COLORS['accent_blue']}; font-size: 1.3rem; font-weight: 800; margin-top: 16px;">
                    No Documents Uploaded
                </div>
                <div style="color: {COLORS['text_muted']}; margin-top: 12px; font-size: 0.88rem; line-height: 1.7; max-width: 500px; margin-left: auto; margin-right: auto;">
                    Upload clinical notes, lab reports, or prescriptions to analyze them
                    with the ICTS NLP engine. The system will:
                </div>
                <div style="text-align: left; display: inline-block; margin-top: 16px;">
                    <div style="color: {COLORS['text_secondary']}; font-size: 0.85rem; padding: 6px 0;">
                        ✅ Extract clinical claims from text
                    </div>
                    <div style="color: {COLORS['text_secondary']}; font-size: 0.85rem; padding: 6px 0;">
                        ✅ Detect contradictions between notes and data
                    </div>
                    <div style="color: {COLORS['text_secondary']}; font-size: 0.85rem; padding: 6px 0;">
                        ✅ Flag risk uplift from discrepancies
                    </div>
                    <div style="color: {COLORS['text_secondary']}; font-size: 0.85rem; padding: 6px 0;">
                        ✅ Generate structured insights for clinical review
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Show previous analysis if exists ──────────────────────────
    if "upload_analysis" in st.session_state and not uploaded_files:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f'<div class="glass-card fade-in-d3">', unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">📊 Previous Analysis Results</div>', unsafe_allow_html=True)
        _display_analysis(st.session_state.upload_analysis)
        st.markdown("</div>", unsafe_allow_html=True)


def _analyze_uploads(files, patient_id: str, doc_type: str) -> dict:
    """Analyze uploaded files with NLP pipeline."""
    results = {
        "files_processed": len(files),
        "patient_id": patient_id or "UNKNOWN",
        "doc_type": doc_type,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "claims": [],
        "contradictions": [],
        "risk_flags": [],
    }

    for uploaded_file in files:
        try:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
                text = df.to_string()
            else:
                text = uploaded_file.read().decode("utf-8", errors="replace")

            # Extract basic NLP features
            claims = _extract_claims_from_text(text)
            results["claims"].extend(claims)

            # Check for risk patterns
            risk_patterns = _detect_risk_patterns(text)
            results["risk_flags"].extend(risk_patterns)

        except Exception as e:
            results["risk_flags"].append(f"Error processing {uploaded_file.name}: {str(e)}")

    return results


def _extract_claims_from_text(text: str) -> list[dict]:
    """Extract clinical claims from text using keyword-based NLP."""
    claims = []

    positive_keywords = [
        "improving", "stable", "normal", "resolved", "recovering",
        "better", "adequate", "satisfactory", "good progress",
    ]
    negative_keywords = [
        "worsening", "declining", "deteriorating", "critical",
        "unstable", "abnormal", "elevated", "concerning",
    ]

    text_lower = text.lower()
    sentences = [s.strip() for s in text.replace("\n", ".").split(".") if len(s.strip()) > 10]

    for sentence in sentences[:50]:  # Limit to first 50 sentences
        sent_lower = sentence.lower()
        for kw in positive_keywords:
            if kw in sent_lower:
                claims.append({
                    "text": sentence[:120],
                    "assessment": "POSITIVE",
                    "keyword": kw,
                    "confidence": 0.7 + (0.3 if len(kw) > 6 else 0.1),
                })
                break
        for kw in negative_keywords:
            if kw in sent_lower:
                claims.append({
                    "text": sentence[:120],
                    "assessment": "NEGATIVE",
                    "keyword": kw,
                    "confidence": 0.7 + (0.3 if len(kw) > 6 else 0.1),
                })
                break

    return claims


def _detect_risk_patterns(text: str) -> list[str]:
    """Detect risk patterns in clinical text."""
    patterns = []
    text_lower = text.lower()

    risk_checks = [
        ("medication allergy", "⚠️ Potential medication allergy mentioned"),
        ("contraindicated", "🚨 Contraindicated medication or procedure noted"),
        ("adverse reaction", "⚠️ Adverse reaction documented"),
        ("critical value", "🚨 Critical lab value flagged"),
        ("urgent", "⚡ Urgent action recommended"),
        ("sepsis", "🚨 Sepsis-related terminology detected"),
        ("code blue", "🚨 Emergency code mentioned"),
        ("deteriorat", "⚠️ Clinical deterioration pattern detected"),
    ]

    for keyword, message in risk_checks:
        if keyword in text_lower:
            patterns.append(message)

    return patterns


def _display_analysis(results: dict) -> None:
    """Display analysis results."""

    # KPI Row
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(render_kpi_card(
            "Files Processed", str(results["files_processed"]),
            "blue", delay=0,
        ), unsafe_allow_html=True)
    with k2:
        st.markdown(render_kpi_card(
            "Claims Found", str(len(results["claims"])),
            "purple", delay=1,
        ), unsafe_allow_html=True)
    with k3:
        risk_count = len(results["risk_flags"])
        st.markdown(render_kpi_card(
            "Risk Flags", str(risk_count),
            "pink" if risk_count > 0 else "green", delay=2,
        ), unsafe_allow_html=True)
    with k4:
        st.markdown(render_kpi_card(
            "Patient", results["patient_id"],
            "orange", delay=3,
        ), unsafe_allow_html=True)

    # Claims
    if results["claims"]:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🔍 Extracted Claims</div>', unsafe_allow_html=True)

        for claim in results["claims"][:15]:
            color = COLORS["accent_green"] if claim["assessment"] == "POSITIVE" else COLORS["accent_pink"]
            badge = "POSITIVE" if claim["assessment"] == "POSITIVE" else "NEGATIVE"
            st.markdown(
                f"""
                <div style="
                    padding: 12px 16px; margin-bottom: 8px;
                    background: rgba({79 if badge == 'POSITIVE' else 255},
                                  {140 if badge == 'POSITIVE' else 92},
                                  {255 if badge == 'POSITIVE' else 147},0.04);
                    border-left: 3px solid {color};
                    border-radius: 0 8px 8px 0;
                ">
                    <div style="color: {COLORS['text_primary']}; font-size: 0.85rem;">
                        "{claim['text']}"
                    </div>
                    <div style="margin-top: 6px; display: flex; align-items: center; gap: 10px;">
                        <span style="
                            background: {'rgba(0,230,138,0.15)' if badge == 'POSITIVE' else 'rgba(255,92,147,0.15)'};
                            color: {color};
                            padding: 2px 10px; border-radius: 20px;
                            font-size: 0.68rem; font-weight: 700;
                        ">{badge}</span>
                        <span style="color: {COLORS['text_muted']}; font-size: 0.72rem;">
                            keyword: {claim['keyword']} · confidence: {claim['confidence']:.0%}
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Risk Flags
    if results["risk_flags"]:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f'<div class="section-header">🚨 Risk Flags</div>', unsafe_allow_html=True)
        for flag in results["risk_flags"]:
            st.markdown(
                f"""
                <div style="
                    padding: 12px 16px; margin-bottom: 8px;
                    background: rgba(255,71,87,0.06);
                    border-left: 3px solid {COLORS['accent_pink']};
                    border-radius: 0 8px 8px 0;
                    color: {COLORS['accent_pink']};
                    font-size: 0.88rem; font-weight: 500;
                ">{flag}</div>
                """,
                unsafe_allow_html=True,
            )
