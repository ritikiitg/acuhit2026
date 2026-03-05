"""
Trajectory Engine — Main orchestrator for Module A.

Coordinates timeline building and temporal feature extraction
into a single pipeline step.
"""

from __future__ import annotations

import pandas as pd

from icts.logging import get_logger
from icts.modules.trajectory.features import TemporalFeatureExtractor
from icts.modules.trajectory.timeline import TimelineBuilder

logger = get_logger(__name__)


class TrajectoryEngine:
    """Module A: Patient Trajectory Engine.

    Orchestrates the full trajectory analysis pipeline:
    1. Build unified timelines from raw data
    2. Extract temporal features
    3. Return feature matrix for downstream modules
    """

    def __init__(self) -> None:
        self.timeline_builder = TimelineBuilder()
        self.feature_extractor = TemporalFeatureExtractor()
        self._timeline: pd.DataFrame | None = None

    def process(
        self,
        patients: pd.DataFrame,
        labs: pd.DataFrame,
        vitals: pd.DataFrame,
        notes: pd.DataFrame,
    ) -> pd.DataFrame:
        """Run the full trajectory pipeline.

        Args:
            patients: Patient demographics.
            labs: Preprocessed lab results.
            vitals: Preprocessed vital signs.
            notes: Preprocessed clinical notes.

        Returns:
            DataFrame with temporal features (one row per patient).
        """
        logger.info("trajectory_engine_start")

        # Step 1: Build unified timelines
        self._timeline = self.timeline_builder.build(
            patients, labs, vitals, notes
        )

        # Step 2: Extract temporal features
        features = self.feature_extractor.extract(self._timeline)

        logger.info(
            "trajectory_engine_complete",
            n_features=len(features.columns) - 1,  # Exclude patient_id
            n_patients=len(features),
        )
        return features

    @property
    def timeline(self) -> pd.DataFrame | None:
        """Access the built timeline (available after process())."""
        return self._timeline
