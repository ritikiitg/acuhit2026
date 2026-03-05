"""
SHAP Explainer — Generate interpretable explanations for predictions.

Wraps SHAP to provide feature importance analysis, waterfall plots,
and clinician-friendly explanations for each prediction.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


class SHAPExplainer:
    """Generate SHAP-based explanations for ICTS predictions.

    Provides:
    - Global feature importance (which features matter most overall)
    - Local explanations (why THIS patient got THIS prediction)
    - Module-level attribution (how much does each module contribute)
    """

    def __init__(self) -> None:
        self._shap_values: np.ndarray | None = None
        self._feature_names: list[str] = []

    def explain(
        self,
        model: Any,
        X: pd.DataFrame,
        feature_names: list[str] | None = None,
    ) -> dict[str, Any]:
        """Generate SHAP explanations.

        Args:
            model: Trained LightGBM model (Booster).
            X: Feature matrix.
            feature_names: Optional feature names.

        Returns:
            Dict with global_importance, local_explanations.
        """
        try:
            import shap
        except ImportError:
            logger.warning("shap_not_installed", msg="SHAP not available, skipping explanations")
            return {"global_importance": {}, "local_explanations": []}

        self._feature_names = feature_names or list(X.columns)

        logger.info("computing_shap", n_samples=len(X))

        # Use TreeExplainer for LightGBM
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X)

        # Handle multi-class (returns list of arrays)
        if isinstance(shap_values, list):
            # Use the SHAP values for the most common class or mean absolute
            self._shap_values = np.mean(
                [np.abs(sv) for sv in shap_values], axis=0
            )
        else:
            self._shap_values = np.abs(shap_values)

        # Global importance
        global_importance = self._compute_global_importance()

        # Local explanations (top features per patient)
        local_explanations = self._compute_local_explanations(X, shap_values)

        logger.info("shap_complete", n_features=len(global_importance))

        return {
            "global_importance": global_importance,
            "local_explanations": local_explanations,
        }

    def _compute_global_importance(self) -> dict[str, float]:
        """Compute mean absolute SHAP values (global importance)."""
        if self._shap_values is None:
            return {}

        mean_abs = np.mean(self._shap_values, axis=0)
        importance = dict(zip(self._feature_names, mean_abs))

        # Sort by importance
        importance = dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))

        return {k: round(float(v), 6) for k, v in importance.items()}

    def _compute_local_explanations(
        self,
        X: pd.DataFrame,
        shap_values: np.ndarray | list,
        top_k: int = 5,
    ) -> list[dict]:
        """Compute top-K feature explanations per patient."""
        explanations = []

        if isinstance(shap_values, list):
            # Multi-class: use first class for simplicity
            sv = shap_values[0]
        else:
            sv = shap_values

        for i in range(len(X)):
            patient_shap = sv[i] if sv.ndim > 1 else sv
            if isinstance(patient_shap, np.ndarray) and len(patient_shap) == len(self._feature_names):
                # Sort by absolute value
                indices = np.argsort(np.abs(patient_shap))[::-1][:top_k]
                top_features = [
                    {
                        "feature": self._feature_names[idx],
                        "shap_value": round(float(patient_shap[idx]), 4),
                        "feature_value": round(float(X.iloc[i, idx]), 4)
                        if isinstance(X.iloc[i, idx], (int, float, np.number))
                        else str(X.iloc[i, idx]),
                        "module": self._classify_feature_module(self._feature_names[idx]),
                    }
                    for idx in indices
                ]
                explanations.append({"patient_index": i, "top_features": top_features})

        return explanations

    @staticmethod
    def _classify_feature_module(feature_name: str) -> str:
        """Classify which ICTS module a feature belongs to."""
        trajectory_keywords = [
            "events", "density", "velocity", "inter_event", "cross_modal",
            "gap", "accelerating", "half_density", "missingness", "unique_lab",
            "unique_vital", "diversity", "rapid_note",
        ]
        mors_keywords = [
            "cardiac", "respiratory", "renal", "inflammatory", "gri",
            "score", "heart_rate", "spo2", "creatinine", "crp", "bun",
            "wbc", "lactate", "map", "temperature", "weakest",
        ]
        ccd_keywords = [
            "contradiction", "claim", "hedged", "risk_uplift", "improving_claims",
            "stable_claims", "worsening_claims",
        ]
        static_keywords = ["age", "is_male", "is_emergency", "is_elective"]

        name_lower = feature_name.lower()
        if any(kw in name_lower for kw in ccd_keywords):
            return "contradiction_detector"
        if any(kw in name_lower for kw in mors_keywords):
            return "organ_scores"
        if any(kw in name_lower for kw in trajectory_keywords):
            return "trajectory"
        if any(kw in name_lower for kw in static_keywords):
            return "static"
        return "unknown"

    def get_module_attribution(self) -> dict[str, float]:
        """Calculate percentage attribution per ICTS module."""
        importance = self._compute_global_importance()
        module_totals: dict[str, float] = {}

        for feature, value in importance.items():
            module = self._classify_feature_module(feature)
            module_totals[module] = module_totals.get(module, 0) + value

        total = sum(module_totals.values())
        if total == 0:
            return {}

        return {
            module: round(val / total * 100, 1)
            for module, val in sorted(
                module_totals.items(), key=lambda x: x[1], reverse=True
            )
        }
