"""
Cardiac Reserve Calculator.

Evaluates cardiac system reserve from heart rate variability, blood pressure
trends, and lactate levels. Based on autonomic reserve indicators
(Shaffer & Ginsberg, 2017).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection
from icts.modules.organ_scores.base import BaseOrganScorer


class CardiacScorer(BaseOrganScorer):
    """Calculate cardiac reserve score (0-100).

    Components:
    - Heart rate stability (HR variability and mean)
    - Blood pressure adequacy (MAP trend)
    - Lactate level (tissue perfusion marker)
    """

    @property
    def organ_system(self) -> OrganSystem:
        return OrganSystem.CARDIAC

    def compute_score(self, labs: pd.DataFrame, vitals: pd.DataFrame) -> dict:
        components: dict[str, float] = {}
        scores: list[float] = []

        # ── Heart Rate Component ─────────────────────────────────────
        hr_vals = self._extract_vital(vitals, "heart_rate")
        if len(hr_vals) > 0:
            # Normal HR: 60-100. Score penalizes both tachy and bradycardia
            latest_hr = hr_vals[-1]
            hr_score = self._hr_reserve(latest_hr)
            components["heart_rate"] = round(latest_hr, 1)
            components["heart_rate_score"] = round(hr_score, 1)
            scores.append(hr_score)

            # HR Variability — higher variability = better autonomic reserve
            if len(hr_vals) >= 3:
                hr_cv = self.compute_volatility(hr_vals)
                # Moderate variability (0.05-0.15) is healthy
                hrv_score = self.normalize_to_score(
                    hr_cv, optimal=0.10, worst=0.40, invert=True
                )
                components["hr_variability"] = round(hr_cv, 4)
                scores.append(hrv_score)

        # ── Blood Pressure Component ─────────────────────────────────
        sbp_vals = self._extract_vital(vitals, "systolic_bp")
        dbp_vals = self._extract_vital(vitals, "diastolic_bp")
        if len(sbp_vals) > 0 and len(dbp_vals) > 0:
            # MAP ≈ DBP + 1/3(SBP - DBP)
            latest_map = dbp_vals[-1] + (sbp_vals[-1] - dbp_vals[-1]) / 3
            # MAP 65-110 is normal. Below 65 = shock territory
            map_score = self.normalize_to_score(
                latest_map, optimal=85, worst=40
            )
            components["map"] = round(latest_map, 1)
            components["map_score"] = round(map_score, 1)
            scores.append(map_score)

        # ── Lactate Component ────────────────────────────────────────
        lactate_vals = self._extract_lab(labs, "lactate")
        if len(lactate_vals) > 0:
            latest_lactate = lactate_vals[-1]
            # Normal < 2.0. Critical > 4.0
            lactate_score = self.normalize_to_score(
                latest_lactate, optimal=1.0, worst=8.0, invert=True
            )
            components["lactate"] = round(latest_lactate, 2)
            components["lactate_score"] = round(lactate_score, 1)
            scores.append(lactate_score)

        # ── Aggregate ────────────────────────────────────────────────
        if not scores:
            return {
                "score": 50.0,  # Default when no data available
                "direction": TrendDirection.STABLE,
                "velocity": 0.0,
                "components": components,
            }

        final_score = float(np.mean(scores))

        # Compute trend from HR (primary cardiac indicator)
        if len(hr_vals) >= 3:
            slope, direction = self.compute_trend(hr_vals)
            # For HR: positive slope (rising HR) = worsening
            if slope > 0.5:
                direction = TrendDirection.WORSENING
            elif slope < -0.5:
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
    def _hr_reserve(hr: float) -> float:
        """Convert heart rate to reserve score. Penalize tachy & brady."""
        if 60 <= hr <= 100:
            return 100.0
        elif hr < 60:
            return max(0, 100 - (60 - hr) * 3)
        else:
            return max(0, 100 - (hr - 100) * 2)

    @staticmethod
    def _extract_vital(vitals: pd.DataFrame, vital_type: str) -> np.ndarray:
        if vitals.empty or "vital_type" not in vitals.columns:
            return np.array([])
        mask = vitals["vital_type"] == vital_type
        return vitals.loc[mask, "value"].dropna().values

    @staticmethod
    def _extract_lab(labs: pd.DataFrame, test_name: str) -> np.ndarray:
        if labs.empty or "test_name" not in labs.columns:
            return np.array([])
        mask = labs["test_name"].str.lower() == test_name.lower()
        return labs.loc[mask, "value"].dropna().values
