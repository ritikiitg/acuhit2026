"""
Renal Reserve Calculator.

Evaluates renal system reserve from creatinine trajectory, BUN levels,
and electrolyte stability. Based on KDIGO AKI staging criteria and
creatinine kinetics (Waikar & Bonventre).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection
from icts.modules.organ_scores.base import BaseOrganScorer


class RenalScorer(BaseOrganScorer):
    """Calculate renal reserve score (0-100).

    Components:
    - Creatinine level and trajectory (KDIGO-inspired)
    - BUN level
    - Electrolyte stability (potassium, sodium)
    """

    @property
    def organ_system(self) -> OrganSystem:
        return OrganSystem.RENAL

    def compute_score(self, labs: pd.DataFrame, vitals: pd.DataFrame) -> dict:
        components: dict[str, float] = {}
        scores: list[float] = []

        # ── Creatinine Component ─────────────────────────────────────
        creat_vals = self._extract_lab(labs, "creatinine")
        if len(creat_vals) > 0:
            latest_creat = creat_vals[-1]
            # Normal: 0.6-1.2. Severe AKI: >4.0
            creat_score = self.normalize_to_score(
                latest_creat, optimal=0.9, worst=5.0, invert=True
            )
            components["creatinine"] = round(latest_creat, 2)
            components["creatinine_score"] = round(creat_score, 1)
            scores.append(creat_score * 1.5)  # Weight creatinine more heavily

            # Creatinine rise detection (KDIGO Stage 1: 1.5x baseline)
            if len(creat_vals) >= 2:
                baseline = creat_vals[0]
                ratio = latest_creat / max(baseline, 0.1)
                components["creatinine_ratio"] = round(ratio, 2)
                if ratio >= 3.0:
                    scores.append(10.0)  # KDIGO Stage 3
                elif ratio >= 2.0:
                    scores.append(30.0)  # KDIGO Stage 2
                elif ratio >= 1.5:
                    scores.append(55.0)  # KDIGO Stage 1

        # ── BUN Component ────────────────────────────────────────────
        bun_vals = self._extract_lab(labs, "bun")
        if len(bun_vals) > 0:
            latest_bun = bun_vals[-1]
            bun_score = self.normalize_to_score(
                latest_bun, optimal=12, worst=80, invert=True
            )
            components["bun"] = round(latest_bun, 1)
            components["bun_score"] = round(bun_score, 1)
            scores.append(bun_score)

        # ── Potassium Component ──────────────────────────────────────
        k_vals = self._extract_lab(labs, "potassium")
        if len(k_vals) > 0:
            latest_k = k_vals[-1]
            # Normal: 3.5-5.0. Both hypo and hyperkalemia are bad
            k_score = self._electrolyte_reserve(latest_k, 3.5, 5.0, 2.0, 7.0)
            components["potassium"] = round(latest_k, 2)
            components["potassium_score"] = round(k_score, 1)
            scores.append(k_score)

        # ── Sodium Component ─────────────────────────────────────────
        na_vals = self._extract_lab(labs, "sodium")
        if len(na_vals) > 0:
            latest_na = na_vals[-1]
            na_score = self._electrolyte_reserve(latest_na, 136, 145, 120, 160)
            components["sodium"] = round(latest_na, 1)
            components["sodium_score"] = round(na_score, 1)
            scores.append(na_score)

        # ── Aggregate ────────────────────────────────────────────────
        if not scores:
            return {
                "score": 50.0,
                "direction": TrendDirection.STABLE,
                "velocity": 0.0,
                "components": components,
            }

        final_score = float(np.mean(scores))

        # Compute trend from creatinine
        if len(creat_vals) >= 3:
            slope, _ = self.compute_trend(creat_vals)
            # For creatinine: positive slope = worsening
            if slope > 0.05:
                direction = TrendDirection.WORSENING
            elif slope < -0.05:
                direction = TrendDirection.IMPROVING
            else:
                direction = TrendDirection.STABLE
            velocity = -slope  # Invert so positive = improving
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
    def _electrolyte_reserve(
        value: float,
        normal_lo: float,
        normal_hi: float,
        critical_lo: float,
        critical_hi: float,
    ) -> float:
        """Score electrolyte — penalize both hypo and hyper states."""
        if normal_lo <= value <= normal_hi:
            return 100.0
        if value < normal_lo:
            distance = normal_lo - value
            max_distance = normal_lo - critical_lo
            return max(0, 100 * (1 - distance / max(max_distance, 0.1)))
        else:
            distance = value - normal_hi
            max_distance = critical_hi - normal_hi
            return max(0, 100 * (1 - distance / max(max_distance, 0.1)))

    @staticmethod
    def _extract_lab(labs: pd.DataFrame, test_name: str) -> np.ndarray:
        if labs.empty or "test_name" not in labs.columns:
            return np.array([])
        mask = labs["test_name"].str.lower() == test_name.lower()
        return labs.loc[mask, "value"].dropna().values
