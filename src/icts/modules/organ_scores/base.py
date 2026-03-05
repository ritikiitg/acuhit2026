"""
Base Organ Scorer — Abstract interface for all organ system scorers.

All organ reserve calculators follow the same interface:
input a patient's time-series data → output a 0-100 score with trend direction.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection


class BaseOrganScorer(ABC):
    """Abstract base class for organ system reserve scorers.

    Each scorer takes time-series data for a specific organ system
    and outputs a reserve score (0-100) with trend information.
    """

    @property
    @abstractmethod
    def organ_system(self) -> OrganSystem:
        """The organ system this scorer evaluates."""
        ...

    @abstractmethod
    def compute_score(
        self, labs: pd.DataFrame, vitals: pd.DataFrame
    ) -> dict:
        """Compute the organ reserve score.

        Args:
            labs: Lab results filtered for this patient.
            vitals: Vital signs filtered for this patient.

        Returns:
            Dict with keys: score, direction, velocity, components.
        """
        ...

    # ── Shared utility methods ───────────────────────────────────────

    @staticmethod
    def compute_trend(values: np.ndarray, timestamps: np.ndarray | None = None) -> tuple[float, TrendDirection]:
        """Compute the trend slope and classify direction.

        Args:
            values: Array of measurement values (time-ordered).
            timestamps: Optional array of timestamps in hours.

        Returns:
            Tuple of (slope, TrendDirection).
        """
        if len(values) < 2:
            return 0.0, TrendDirection.STABLE

        if timestamps is not None and len(timestamps) == len(values):
            x = timestamps - timestamps[0]
        else:
            x = np.arange(len(values), dtype=float)

        # Simple linear regression slope
        x_mean = np.mean(x)
        y_mean = np.mean(values)
        denominator = np.sum((x - x_mean) ** 2)

        if denominator == 0:
            return 0.0, TrendDirection.STABLE

        slope = np.sum((x - x_mean) * (values - y_mean)) / denominator

        # Classify direction based on slope magnitude relative to mean
        relative_slope = slope / max(abs(y_mean), 1e-6)

        if relative_slope > 0.01:
            direction = TrendDirection.IMPROVING
        elif relative_slope < -0.01:
            direction = TrendDirection.WORSENING
        else:
            direction = TrendDirection.STABLE

        return float(slope), direction

    @staticmethod
    def normalize_to_score(
        value: float,
        optimal: float,
        worst: float,
        invert: bool = False,
    ) -> float:
        """Normalize a clinical value to a 0-100 reserve score.

        Args:
            value: Current measurement value.
            optimal: The optimal/normal value (maps to score 100).
            worst: The worst/critical value (maps to score 0).
            invert: If True, higher values = worse (e.g., creatinine).

        Returns:
            Score between 0 and 100.
        """
        if optimal == worst:
            return 50.0

        if invert:
            # Higher value = worse (creatinine, CRP, heart rate)
            ratio = (worst - value) / (worst - optimal)
        else:
            # Higher value = better (SpO2, hemoglobin)
            ratio = (value - worst) / (optimal - worst)

        return float(np.clip(ratio * 100, 0, 100))

    @staticmethod
    def compute_volatility(values: np.ndarray) -> float:
        """Compute volatility (coefficient of variation) of measurements."""
        if len(values) < 2:
            return 0.0
        mean = np.mean(values)
        if abs(mean) < 1e-6:
            return 0.0
        return float(np.std(values) / abs(mean))

    @staticmethod
    def get_latest_values(
        df: pd.DataFrame,
        name_col: str,
        value_col: str,
        names: list[str],
        n_latest: int = 5,
    ) -> dict[str, np.ndarray]:
        """Get the latest N values for each measurement name."""
        result = {}
        for name in names:
            mask = df[name_col].str.lower() == name.lower()
            subset = df.loc[mask, value_col].dropna().values
            result[name] = subset[-n_latest:] if len(subset) > n_latest else subset
        return result
