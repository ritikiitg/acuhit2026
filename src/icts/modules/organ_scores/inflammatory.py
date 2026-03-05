"""
Inflammatory Load Calculator.

Evaluates systemic inflammation from CRP/PCT trajectories, WBC dynamics,
and temperature patterns. Based on CRP kinetics in critical illness
(Povoa et al.).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection
from icts.modules.organ_scores.base import BaseOrganScorer


class InflammatoryScorer(BaseOrganScorer):
    """Calculate inflammatory load score (0-100).

    Note: For inflammation, a HIGH score means LOW inflammation
    (= good reserve). Think of it as "inflammatory reserve" — how much
    capacity the body has before inflammation becomes critical.

    Components:
    - CRP level and trajectory
    - WBC count
    - Temperature pattern
    """

    @property
    def organ_system(self) -> OrganSystem:
        return OrganSystem.INFLAMMATORY

    def compute_score(self, labs: pd.DataFrame, vitals: pd.DataFrame) -> dict:
        components: dict[str, float] = {}
        scores: list[float] = []

        # ── CRP Component ────────────────────────────────────────────
        crp_vals = self._extract_lab(labs, "crp")
        if len(crp_vals) > 0:
            latest_crp = crp_vals[-1]
            # Normal: <10. Severe: >200
            crp_score = self.normalize_to_score(
                latest_crp, optimal=3.0, worst=300.0, invert=True
            )
            components["crp"] = round(latest_crp, 1)
            components["crp_score"] = round(crp_score, 1)
            scores.append(crp_score * 1.3)  # CRP is primary marker

        # ── WBC Component ────────────────────────────────────────────
        wbc_vals = self._extract_lab(labs, "wbc")
        if len(wbc_vals) > 0:
            latest_wbc = wbc_vals[-1]
            # Normal: 4.5-11. Both leukopenia and leukocytosis are bad
            wbc_score = self._wbc_reserve(latest_wbc)
            components["wbc"] = round(latest_wbc, 1)
            components["wbc_score"] = round(wbc_score, 1)
            scores.append(wbc_score)

        # ── Temperature Component ────────────────────────────────────
        temp_vals = self._extract_vital(vitals, "temperature")
        if len(temp_vals) > 0:
            latest_temp = temp_vals[-1]
            temp_score = self._temperature_reserve(latest_temp)
            components["temperature"] = round(latest_temp, 1)
            components["temp_score"] = round(temp_score, 1)
            scores.append(temp_score)

            # Fever pattern (how many readings are febrile)
            if len(temp_vals) >= 3:
                fever_count = sum(1 for t in temp_vals if t > 38.0)
                fever_ratio = fever_count / len(temp_vals)
                components["fever_ratio"] = round(fever_ratio, 2)

        # ── Aggregate ────────────────────────────────────────────────
        if not scores:
            return {
                "score": 50.0,
                "direction": TrendDirection.STABLE,
                "velocity": 0.0,
                "components": components,
            }

        final_score = float(np.mean(scores))

        # Compute trend from CRP (primary inflammation marker)
        if len(crp_vals) >= 3:
            slope, _ = self.compute_trend(crp_vals)
            # For CRP: positive slope (rising CRP) = worsening inflammation
            if slope > 1.0:
                direction = TrendDirection.WORSENING
            elif slope < -1.0:
                direction = TrendDirection.IMPROVING
            else:
                direction = TrendDirection.STABLE
            velocity = -slope  # Invert so positive = improving (less inflammation)
        else:
            direction = TrendDirection.STABLE
            velocity = 0.0

        return {
            "score": round(np.clip(final_score, 0, 100), 1),
            "direction": direction,
            "velocity": round(velocity, 4),
            "components": components,
        }

    @staticmethod
    def _wbc_reserve(wbc: float) -> float:
        """Score WBC — both leukopenia and leukocytosis reduce reserve."""
        if 4.5 <= wbc <= 11:
            return 100.0
        elif wbc < 4.5:
            return max(0, 100 - (4.5 - wbc) * 20)
        else:
            return max(0, 100 - (wbc - 11) * 5)

    @staticmethod
    def _temperature_reserve(temp: float) -> float:
        """Score temperature — fever and hypothermia both reduce reserve."""
        if 36.1 <= temp <= 37.8:
            return 100.0
        elif temp > 37.8:
            return max(0, 100 - (temp - 37.8) * 30)
        else:
            return max(0, 100 - (36.1 - temp) * 40)

    @staticmethod
    def _extract_lab(labs: pd.DataFrame, test_name: str) -> np.ndarray:
        if labs.empty or "test_name" not in labs.columns:
            return np.array([])
        mask = labs["test_name"].str.lower() == test_name.lower()
        return labs.loc[mask, "value"].dropna().values

    @staticmethod
    def _extract_vital(vitals: pd.DataFrame, vital_type: str) -> np.ndarray:
        if vitals.empty or "vital_type" not in vitals.columns:
            return np.array([])
        mask = vitals["vital_type"] == vital_type
        return vitals.loc[mask, "value"].dropna().values
