"""
Temporal Feature Extractor — Extract trajectory-based features from event timelines.

Computes features that capture the TEMPORAL DYNAMICS of a patient's journey:
- Event density (how frantically is the team intervening?)
- Event velocity (are tests being ordered faster?)
- Inter-event gaps
- Cross-modal timing patterns
- Missingness signals
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


class TemporalFeatureExtractor:
    """Extract temporal features from unified patient timelines.

    These features capture patterns in the TIMING and DENSITY of
    clinical events — signals that standard tabular models miss entirely.
    """

    def extract(self, timeline: pd.DataFrame) -> pd.DataFrame:
        """Extract temporal features for all patients.

        Args:
            timeline: Unified event timeline from TimelineBuilder.

        Returns:
            DataFrame with one row per patient, temporal feature columns.
        """
        if timeline.empty:
            return pd.DataFrame()

        features = []
        for patient_id, group in timeline.groupby("patient_id"):
            feat = self._extract_patient_features(patient_id, group)
            features.append(feat)

        result = pd.DataFrame(features)
        logger.info("temporal_features_extracted", patients=len(result))
        return result

    def _extract_patient_features(
        self, patient_id: str, events: pd.DataFrame
    ) -> dict:
        """Extract all temporal features for a single patient."""
        events = events.sort_values("timestamp")
        total_hours = self._get_total_hours(events)

        features: dict = {"patient_id": patient_id}

        # ── Event counts and density ─────────────────────────────────
        features.update(self._event_density_features(events, total_hours))

        # ── Inter-event timing ───────────────────────────────────────
        features.update(self._inter_event_features(events))

        # ── Event velocity (acceleration) ────────────────────────────
        features.update(self._velocity_features(events, total_hours))

        # ── Cross-modal timing ───────────────────────────────────────
        features.update(self._cross_modal_features(events))

        # ── Missingness signals ──────────────────────────────────────
        features.update(self._missingness_features(events, total_hours))

        return features

    # ── Feature group: Event density ─────────────────────────────────

    def _event_density_features(
        self, events: pd.DataFrame, total_hours: float
    ) -> dict:
        """How many events per unit time? High density = high clinical concern."""
        n_events = len(events)
        safe_hours = max(total_hours, 1)

        # Count by type
        type_counts = events["event_type"].value_counts().to_dict()

        return {
            "total_events": n_events,
            "events_per_hour": round(n_events / safe_hours, 4),
            "total_hours": round(total_hours, 2),
            "n_lab_events": type_counts.get("lab", 0),
            "n_vital_events": type_counts.get("vital", 0),
            "n_note_events": type_counts.get("note", 0),
            "lab_density": round(type_counts.get("lab", 0) / safe_hours, 4),
            "vital_density": round(type_counts.get("vital", 0) / safe_hours, 4),
            "note_density": round(type_counts.get("note", 0) / safe_hours, 4),
        }

    # ── Feature group: Inter-event timing ────────────────────────────

    def _inter_event_features(self, events: pd.DataFrame) -> dict:
        """Statistics on the gaps between consecutive events."""
        if len(events) < 2:
            return {
                "mean_inter_event_hours": 0,
                "std_inter_event_hours": 0,
                "min_inter_event_hours": 0,
                "max_inter_event_hours": 0,
                "median_inter_event_hours": 0,
            }

        timestamps = pd.to_datetime(events["timestamp"])
        gaps_hours = timestamps.diff().dt.total_seconds().dropna() / 3600

        return {
            "mean_inter_event_hours": round(gaps_hours.mean(), 4),
            "std_inter_event_hours": round(gaps_hours.std(), 4) if len(gaps_hours) > 1 else 0,
            "min_inter_event_hours": round(gaps_hours.min(), 4),
            "max_inter_event_hours": round(gaps_hours.max(), 4),
            "median_inter_event_hours": round(gaps_hours.median(), 4),
        }

    # ── Feature group: Event velocity/acceleration ───────────────────

    def _velocity_features(
        self, events: pd.DataFrame, total_hours: float
    ) -> dict:
        """Are events accelerating? Compare first-half vs second-half density."""
        if total_hours < 2 or len(events) < 4:
            return {
                "velocity_ratio": 1.0,
                "first_half_density": 0,
                "second_half_density": 0,
                "is_accelerating": False,
            }

        mid_time = events["timestamp"].min() + (
            events["timestamp"].max() - events["timestamp"].min()
        ) / 2

        first_half = events[events["timestamp"] <= mid_time]
        second_half = events[events["timestamp"] > mid_time]

        first_density = len(first_half) / max(total_hours / 2, 1)
        second_density = len(second_half) / max(total_hours / 2, 1)

        velocity_ratio = (
            second_density / first_density if first_density > 0 else 1.0
        )

        return {
            "velocity_ratio": round(velocity_ratio, 4),
            "first_half_density": round(first_density, 4),
            "second_half_density": round(second_density, 4),
            "is_accelerating": velocity_ratio > 1.2,
        }

    # ── Feature group: Cross-modal timing ────────────────────────────

    def _cross_modal_features(self, events: pd.DataFrame) -> dict:
        """Detect patterns in how different event types relate in time.

        Example: lab ordered right after a note = doctor saw something concerning.
        """
        lab_times = events[events["event_type"] == "lab"]["timestamp"]
        note_times = events[events["event_type"] == "note"]["timestamp"]

        # Average time gap between notes and nearest subsequent lab
        note_to_lab_gaps = []
        for note_time in pd.to_datetime(note_times):
            subsequent_labs = pd.to_datetime(lab_times)[pd.to_datetime(lab_times) > note_time]
            if len(subsequent_labs) > 0:
                gap = (subsequent_labs.min() - note_time).total_seconds() / 3600
                note_to_lab_gaps.append(gap)

        return {
            "mean_note_to_lab_gap_hours": (
                round(np.mean(note_to_lab_gaps), 4) if note_to_lab_gaps else -1
            ),
            "n_rapid_note_lab_pairs": sum(
                1 for g in note_to_lab_gaps if g < 2
            ),  # Labs within 2h of note
        }

    # ── Feature group: Missingness signals ───────────────────────────

    def _missingness_features(
        self, events: pd.DataFrame, total_hours: float
    ) -> dict:
        """Extract signals from what was NOT measured.

        Which tests were skipped? How many unique test types were ordered?
        """
        lab_events = events[events["event_type"] == "lab"]
        unique_tests = lab_events["event_subtype"].nunique() if not lab_events.empty else 0

        vital_events = events[events["event_type"] == "vital"]
        unique_vitals = vital_events["event_subtype"].nunique() if not vital_events.empty else 0

        return {
            "unique_lab_tests": unique_tests,
            "unique_vital_types": unique_vitals,
            "lab_diversity_rate": round(unique_tests / max(total_hours / 24, 1), 4),
        }

    # ── Helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _get_total_hours(events: pd.DataFrame) -> float:
        """Get total time span in hours."""
        if len(events) < 2:
            return 0
        timestamps = pd.to_datetime(events["timestamp"])
        return (timestamps.max() - timestamps.min()).total_seconds() / 3600
