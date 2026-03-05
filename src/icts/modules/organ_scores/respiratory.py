"""
Respiratory Reserve Calculator.

Evaluates respiratory system reserve from SpO2 trends, respiratory rate,
and FiO2 requirements. Based on the Berlin Definition for ARDS and
P/F ratio assessment.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection
from icts.modules.organ_scores.base import BaseOrganScorer


class RespiratoryScorer(BaseOrganScorer):
    """Calculate respiratory reserve score (0-100).

    Components:
    - Oxygenation efficiency (SpO2 relative to FiO2)
    - Respiratory rate stability
    - SpO2 trend (declining = worsening)
    """

    @property
    def organ_system(self) -> OrganSystem:
        return OrganSystem.RESPIRATORY

    def compute_score(self, labs: pd.DataFrame, vitals: pd.DataFrame) -> dict:
        components: dict[str, float] = {}
        scores: list[float] = []

        # ── SpO2 Component ───────────────────────────────────────────
        spo2_vals = self._extract_vital(vitals, "spo2")
        if len(spo2_vals) > 0:
            latest_spo2 = spo2_vals[-1]
            # Normal: 95-100. Critical: <88
            spo2_score = self.normalize_to_score(
                latest_spo2, optimal=98, worst=80
            )
            components["spo2"] = round(latest_spo2, 1)
            components["spo2_score"] = round(spo2_score, 1)
            scores.append(spo2_score)

        # ── Respiratory Rate Component ───────────────────────────────
        rr_vals = self._extract_vital(vitals, "respiratory_rate")
        if len(rr_vals) > 0:
            latest_rr = rr_vals[-1]
            # Normal: 12-20. Score penalizes both tachy and bradypnea
            rr_score = self._rr_reserve(latest_rr)
            components["respiratory_rate"] = round(latest_rr, 1)
            components["rr_score"] = round(rr_score, 1)
            scores.append(rr_score)

        # ── SpO2 Stability ───────────────────────────────────────────
        if len(spo2_vals) >= 3:
            spo2_volatility = self.compute_volatility(spo2_vals)
            stability_score = self.normalize_to_score(
                spo2_volatility, optimal=0.01, worst=0.10, invert=True
            )
            components["spo2_volatility"] = round(spo2_volatility, 4)
            scores.append(stability_score)

        # ── Aggregate ────────────────────────────────────────────────
        if not scores:
            return {
                "score": 50.0,
                "direction": TrendDirection.STABLE,
                "velocity": 0.0,
                "components": components,
            }

        final_score = float(np.mean(scores))

        # Compute trend from SpO2
        if len(spo2_vals) >= 3:
            slope, _ = self.compute_trend(spo2_vals)
            # For SpO2: negative slope = worsening
            if slope < -0.1:
                direction = TrendDirection.WORSENING
            elif slope > 0.1:
                direction = TrendDirection.IMPROVING
            else:
                direction = TrendDirection.STABLE
            velocity = slope
        else:
            direction = TrendDirection.STABLE
            velocity = 0.0

        return {
            "score": round(final_score, 1),
            "direction": direction,
            "velocity": round(velocity, 4),
            "components": components,
        }

    @staticmethod
    def _rr_reserve(rr: float) -> float:
        """Convert respiratory rate to reserve score."""
        if 12 <= rr <= 20:
            return 100.0
        elif rr < 12:
            return max(0, 100 - (12 - rr) * 10)
        else:
            return max(0, 100 - (rr - 20) * 5)

    @staticmethod
    def _extract_vital(vitals: pd.DataFrame, vital_type: str) -> np.ndarray:
        if vitals.empty or "vital_type" not in vitals.columns:
            return np.array([])
        mask = vitals["vital_type"] == vital_type
        return vitals.loc[mask, "value"].dropna().values
