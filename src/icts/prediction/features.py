"""
Feature Assembler — Merge all module outputs into a unified feature matrix.

Combines features from:
- Module A: Trajectory temporal features
- Module B: MORS organ scores
- Module C: Contradiction signals
- Static: Patient demographics
"""

from __future__ import annotations

import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


class FeatureAssembler:
    """Assemble features from all ICTS modules into a unified matrix.

    This is the integration point where all module outputs come together
    before being fed to the prediction models.
    """

    def assemble(
        self,
        patients: pd.DataFrame,
        trajectory_features: pd.DataFrame,
        mors_features: pd.DataFrame,
        contradiction_features: pd.DataFrame,
    ) -> pd.DataFrame:
        """Merge all feature groups into one DataFrame.

        Args:
            patients: Patient demographics (static features).
            trajectory_features: Output from Module A.
            mors_features: Output from Module B.
            contradiction_features: Output from Module C.

        Returns:
            Unified feature DataFrame, one row per patient.
        """
        logger.info("assembling_features")

        # Start with patient demographics
        features = self._extract_static_features(patients)

        # Merge module outputs
        if not trajectory_features.empty:
            features = features.merge(
                trajectory_features, on="patient_id", how="left"
            )

        if not mors_features.empty:
            features = features.merge(
                mors_features, on="patient_id", how="left"
            )

        if not contradiction_features.empty:
            features = features.merge(
                contradiction_features, on="patient_id", how="left"
            )

        # Add cross-module interaction features
        features = self._add_interaction_features(features)

        # Fill NaN with defaults
        numeric_cols = features.select_dtypes(include="number").columns
        features[numeric_cols] = features[numeric_cols].fillna(0)

        logger.info(
            "features_assembled",
            n_patients=len(features),
            n_features=len(features.columns) - 1,  # Exclude patient_id
        )
        return features

    def _extract_static_features(self, patients: pd.DataFrame) -> pd.DataFrame:
        """Extract static demographic features."""
        static = patients[["patient_id"]].copy()

        if "age" in patients.columns:
            static["age"] = patients["age"]

        if "gender" in patients.columns:
            static["is_male"] = (patients["gender"] == "male").astype(int)

        if "admission_type" in patients.columns:
            static["is_emergency"] = (patients["admission_type"] == "emergency").astype(int)
            static["is_elective"] = (patients["admission_type"] == "elective").astype(int)

        return static

    def _add_interaction_features(self, features: pd.DataFrame) -> pd.DataFrame:
        """Add cross-module interaction features.

        These capture relationships between modules, e.g.,
        contradiction signals are more dangerous when organ scores are low.
        """
        # Contradiction × organ score interactions
        if "has_high_contradiction" in features.columns and "gri_score" in features.columns:
            features["contradiction_x_low_gri"] = (
                features["has_high_contradiction"] * (100 - features["gri_score"]) / 100
            )

        # Event acceleration × worsening organs
        if "is_accelerating" in features.columns and "gri_score" in features.columns:
            features["acceleration_x_low_gri"] = (
                features["is_accelerating"].astype(float) * (100 - features["gri_score"]) / 100
            )

        # Risk uplift × worsening trajectory
        if "max_risk_uplift" in features.columns and "velocity_ratio" in features.columns:
            features["risk_uplift_x_velocity"] = (
                features["max_risk_uplift"] * features["velocity_ratio"]
            )

        return features

    def get_feature_names(self, features: pd.DataFrame) -> list[str]:
        """Get list of feature names (excluding patient_id and targets)."""
        exclude = {"patient_id", "los_days", "trajectory", "discharge_status"}
        return [col for col in features.columns if col not in exclude]
