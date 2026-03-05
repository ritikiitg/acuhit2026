"""
Contradiction Detector — Main orchestrator for Module C.

Coordinates claim extraction, trend analysis, and contradiction
scoring into a single pipeline step.
"""

from __future__ import annotations

import pandas as pd

from icts.domain.scores import ContradictionAlert
from icts.logging import get_logger
from icts.modules.contradiction.claim_extractor import ClaimExtractor
from icts.modules.contradiction.scorer import ContradictionScorer
from icts.modules.contradiction.trend_analyzer import TrendAnalyzer

logger = get_logger(__name__)


class ContradictionDetector:
    """Module C: Clinical Contradiction Detector.

    Orchestrates the full contradiction detection pipeline:
    1. Extract claims from clinical notes (NLP)
    2. Analyze objective trends from MORS scores / raw data
    3. Compare claims vs trends → generate contradiction alerts
    4. Output contradiction features for the fusion model
    """

    def __init__(self) -> None:
        self.claim_extractor = ClaimExtractor()
        self.trend_analyzer = TrendAnalyzer()
        self.contradiction_scorer = ContradictionScorer()
        self._alerts: list[ContradictionAlert] = []

    def process(
        self,
        patients: pd.DataFrame,
        notes: pd.DataFrame,
        labs: pd.DataFrame,
        vitals: pd.DataFrame,
        mors_scores: pd.DataFrame,
    ) -> pd.DataFrame:
        """Run the full contradiction detection pipeline.

        Args:
            patients: Patient demographics.
            notes: Preprocessed clinical notes.
            labs: Preprocessed lab results.
            vitals: Preprocessed vital signs.
            mors_scores: MORS scores from Module B.

        Returns:
            DataFrame with contradiction features (one row per patient).
        """
        logger.info("contradiction_detector_start")
        self._alerts = []

        # Step 1: Extract claims from all notes
        claims = self.claim_extractor.extract_claims(notes)
        logger.info("claims_extracted_total", count=len(claims))

        # Step 2: For each patient, analyze trends and detect contradictions
        results = []
        for patient_id in patients["patient_id"].unique():
            # Get patient-specific data
            patient_claims = [c for c in claims if c.patient_id == patient_id]
            patient_labs = labs[labs["patient_id"] == patient_id]
            patient_vitals = vitals[vitals["patient_id"] == patient_id]
            patient_mors = mors_scores[mors_scores["patient_id"] == patient_id]

            # Analyze objective trends
            trends = self.trend_analyzer.analyze_patient_trends(
                patient_id, patient_mors, patient_labs, patient_vitals
            )

            # Score contradictions
            patient_alerts = []
            for claim in patient_claims:
                alert = self.contradiction_scorer.score(claim, trends)
                if alert is not None:
                    patient_alerts.append(alert)
                    self._alerts.append(alert)

            # Build feature row
            row = self._build_feature_row(patient_id, patient_claims, patient_alerts)
            results.append(row)

        result_df = pd.DataFrame(results)
        logger.info(
            "contradiction_detector_complete",
            patients=len(result_df),
            total_alerts=len(self._alerts),
        )
        return result_df

    @property
    def alerts(self) -> list[ContradictionAlert]:
        """Access detected contradiction alerts (available after process())."""
        return self._alerts

    def _build_feature_row(
        self,
        patient_id: str,
        claims: list,
        alerts: list[ContradictionAlert],
    ) -> dict:
        """Build a feature row from contradiction analysis results."""
        n_claims = len(claims)
        n_contradictions = len(alerts)

        # Severity counts
        severity_counts = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        for alert in alerts:
            severity_counts[alert.severity.value] += 1

        # Max risk uplift
        max_risk_uplift = max(
            (a.risk_uplift for a in alerts), default=0.0
        )
        mean_risk_uplift = (
            sum(a.risk_uplift for a in alerts) / n_contradictions
            if n_contradictions > 0
            else 0.0
        )

        return {
            "patient_id": patient_id,
            # Claim features
            "n_claims": n_claims,
            "n_improving_claims": sum(
                1 for c in claims if c.assessment.value == "improving"
            ),
            "n_stable_claims": sum(
                1 for c in claims if c.assessment.value == "stable"
            ),
            "n_worsening_claims": sum(
                1 for c in claims if c.assessment.value == "worsening"
            ),
            "mean_claim_confidence": (
                sum(c.confidence for c in claims) / n_claims if n_claims > 0 else 0
            ),
            "n_hedged_claims": sum(1 for c in claims if c.is_hedged),
            # Contradiction features
            "n_contradictions": n_contradictions,
            "contradiction_ratio": (
                n_contradictions / n_claims if n_claims > 0 else 0.0
            ),
            "n_low_contradictions": severity_counts["low"],
            "n_medium_contradictions": severity_counts["medium"],
            "n_high_contradictions": severity_counts["high"],
            "n_critical_contradictions": severity_counts["critical"],
            "max_risk_uplift": round(max_risk_uplift, 4),
            "mean_risk_uplift": round(mean_risk_uplift, 4),
            "has_high_contradiction": int(
                severity_counts["high"] + severity_counts["critical"] > 0
            ),
        }
