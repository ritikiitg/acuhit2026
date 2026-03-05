"""
Trend Analyzer — Classify objective data trends for contradiction comparison.

Takes organ scores and raw data to determine the TRUE trajectory
of each organ system, independent of what notes claim.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection
from icts.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ObjectiveTrend:
    """Objective trend for an organ system based on data."""
    organ_system: OrganSystem | None
    direction: TrendDirection
    confidence: float  # How certain we are about this trend
    evidence: str  # What data supports this trend


class TrendAnalyzer:
    """Analyze objective trends from MORS scores and raw data.

    Determines what the DATA actually shows, independent of
    what clinicians documented in their notes.
    """

    def analyze_patient_trends(
        self,
        patient_id: str,
        mors_scores: pd.DataFrame,
        labs: pd.DataFrame,
        vitals: pd.DataFrame,
    ) -> list[ObjectiveTrend]:
        """Analyze objective trends for a patient.

        Args:
            patient_id: Patient identifier.
            mors_scores: MORS scores row for this patient.
            labs: Lab results for this patient.
            vitals: Vital signs for this patient.

        Returns:
            List of ObjectiveTrend objects for each organ system.
        """
        trends = []

        # Use MORS direction if available
        if not mors_scores.empty:
            for system in OrganSystem:
                direction_col = f"{system.value}_direction"
                score_col = f"{system.value}_score"

                if direction_col in mors_scores.columns:
                    direction_str = mors_scores.iloc[0][direction_col]
                    score = mors_scores.iloc[0].get(score_col, 50)

                    direction = TrendDirection(direction_str)
                    confidence = 0.9 if score < 40 or score > 80 else 0.7

                    trends.append(ObjectiveTrend(
                        organ_system=system,
                        direction=direction,
                        confidence=confidence,
                        evidence=f"{system.value} score: {score:.0f}, direction: {direction.value}",
                    ))

        # Fallback: analyze from raw data if MORS not available
        if not trends:
            trends = self._analyze_from_raw_data(labs, vitals)

        # Overall patient trend
        overall = self._compute_overall_trend(trends)
        trends.append(overall)

        return trends

    def _analyze_from_raw_data(
        self, labs: pd.DataFrame, vitals: pd.DataFrame
    ) -> list[ObjectiveTrend]:
        """Analyze trends directly from raw lab/vital data."""
        trends = []

        # Creatinine trend → renal
        if not labs.empty and "test_name" in labs.columns:
            creat_vals = labs[labs["test_name"] == "creatinine"]["value"].dropna().values
            if len(creat_vals) >= 3:
                slope = self._linear_slope(creat_vals)
                direction = (
                    TrendDirection.WORSENING if slope > 0.05
                    else TrendDirection.IMPROVING if slope < -0.05
                    else TrendDirection.STABLE
                )
                trends.append(ObjectiveTrend(
                    organ_system=OrganSystem.RENAL,
                    direction=direction,
                    confidence=0.7,
                    evidence=f"Creatinine slope: {slope:.3f}",
                ))

        # CRP trend → inflammatory
        if not labs.empty and "test_name" in labs.columns:
            crp_vals = labs[labs["test_name"] == "crp"]["value"].dropna().values
            if len(crp_vals) >= 3:
                slope = self._linear_slope(crp_vals)
                direction = (
                    TrendDirection.WORSENING if slope > 1.0
                    else TrendDirection.IMPROVING if slope < -1.0
                    else TrendDirection.STABLE
                )
                trends.append(ObjectiveTrend(
                    organ_system=OrganSystem.INFLAMMATORY,
                    direction=direction,
                    confidence=0.7,
                    evidence=f"CRP slope: {slope:.3f}",
                ))

        return trends

    def _compute_overall_trend(
        self, organ_trends: list[ObjectiveTrend]
    ) -> ObjectiveTrend:
        """Compute overall patient trend from organ-level trends."""
        if not organ_trends:
            return ObjectiveTrend(
                organ_system=None,
                direction=TrendDirection.STABLE,
                confidence=0.5,
                evidence="No data available",
            )

        # If any system is worsening, overall is worsening
        if any(t.direction == TrendDirection.WORSENING for t in organ_trends):
            worsening = [t for t in organ_trends if t.direction == TrendDirection.WORSENING]
            return ObjectiveTrend(
                organ_system=None,
                direction=TrendDirection.WORSENING,
                confidence=max(t.confidence for t in worsening),
                evidence=f"Worsening in: {', '.join(t.organ_system.value for t in worsening if t.organ_system)}",
            )

        if all(t.direction == TrendDirection.IMPROVING for t in organ_trends):
            return ObjectiveTrend(
                organ_system=None,
                direction=TrendDirection.IMPROVING,
                confidence=min(t.confidence for t in organ_trends),
                evidence="All systems improving",
            )

        return ObjectiveTrend(
            organ_system=None,
            direction=TrendDirection.STABLE,
            confidence=0.6,
            evidence="Mixed or stable trends",
        )

    @staticmethod
    def _linear_slope(values: np.ndarray) -> float:
        """Compute simple linear regression slope."""
        x = np.arange(len(values), dtype=float)
        x_mean, y_mean = x.mean(), values.mean()
        denom = np.sum((x - x_mean) ** 2)
        if denom == 0:
            return 0.0
        return float(np.sum((x - x_mean) * (values - y_mean)) / denom)
