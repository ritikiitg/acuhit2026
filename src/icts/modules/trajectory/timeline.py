"""
Timeline Builder — Fuse labs, vitals, and notes into a unified event timeline.

Creates a time-ordered sequence of clinical events for each patient,
enabling temporal analysis across data modalities.
"""

from __future__ import annotations

from enum import Enum

import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


class EventType(str, Enum):
    """Types of clinical events in the timeline."""
    LAB = "lab"
    VITAL = "vital"
    NOTE = "note"
    ADMISSION = "admission"
    DISCHARGE = "discharge"


class TimelineBuilder:
    """Build unified patient timelines from heterogeneous data sources.

    Merges lab results, vital signs, and clinical notes into a single
    time-ordered event stream per patient, enabling cross-modal
    temporal analysis.
    """

    def build(
        self,
        patients: pd.DataFrame,
        labs: pd.DataFrame,
        vitals: pd.DataFrame,
        notes: pd.DataFrame,
    ) -> pd.DataFrame:
        """Build unified timeline for all patients.

        Args:
            patients: Patient demographics with admission/discharge times.
            labs: Lab results with timestamps.
            vitals: Vital signs with timestamps.
            notes: Clinical notes with timestamps.

        Returns:
            DataFrame with columns:
                patient_id, timestamp, event_type, event_subtype,
                value (numeric), text (for notes), metadata (dict)
        """
        logger.info("building_timelines")
        events = []

        # Add admission events
        if "admission_time" in patients.columns:
            admission_events = pd.DataFrame({
                "patient_id": patients["patient_id"],
                "timestamp": pd.to_datetime(patients["admission_time"], format="ISO8601"),
                "event_type": EventType.ADMISSION.value,
                "event_subtype": "admission",
                "value": None,
                "text": None,
            })
            events.append(admission_events)

        # Add lab events
        if not labs.empty:
            lab_events = pd.DataFrame({
                "patient_id": labs["patient_id"],
                "timestamp": pd.to_datetime(labs["timestamp"], format="ISO8601"),
                "event_type": EventType.LAB.value,
                "event_subtype": labs.get("test_name", "unknown"),
                "value": labs.get("value"),
                "text": None,
            })
            events.append(lab_events)

        # Add vital events
        if not vitals.empty:
            vital_events = pd.DataFrame({
                "patient_id": vitals["patient_id"],
                "timestamp": pd.to_datetime(vitals["timestamp"], format="ISO8601"),
                "event_type": EventType.VITAL.value,
                "event_subtype": vitals.get("vital_type", "unknown"),
                "value": vitals.get("value"),
                "text": None,
            })
            events.append(vital_events)

        # Add note events
        if not notes.empty:
            note_events = pd.DataFrame({
                "patient_id": notes["patient_id"],
                "timestamp": pd.to_datetime(notes["timestamp"], format="ISO8601"),
                "event_type": EventType.NOTE.value,
                "event_subtype": notes.get("note_type", "other"),
                "value": None,
                "text": notes.get("text"),
            })
            events.append(note_events)

        # Add discharge events
        if "discharge_time" in patients.columns:
            has_discharge = patients["discharge_time"].notna()
            discharge_events = pd.DataFrame({
                "patient_id": patients.loc[has_discharge, "patient_id"],
                "timestamp": pd.to_datetime(patients.loc[has_discharge, "discharge_time"], format="ISO8601"),
                "event_type": EventType.DISCHARGE.value,
                "event_subtype": "discharge",
                "value": None,
                "text": None,
            })
            events.append(discharge_events)

        if not events:
            logger.warning("no_events_generated")
            return pd.DataFrame()

        # Merge and sort
        timeline = pd.concat(events, ignore_index=True)
        timeline = timeline.sort_values(["patient_id", "timestamp"]).reset_index(drop=True)

        # Add hours since admission
        timeline = self._add_hours_since_admission(timeline, patients)

        logger.info(
            "timelines_built",
            total_events=len(timeline),
            patients=timeline["patient_id"].nunique(),
        )
        return timeline

    def _add_hours_since_admission(
        self, timeline: pd.DataFrame, patients: pd.DataFrame
    ) -> pd.DataFrame:
        """Add column for hours elapsed since admission."""
        if "admission_time" not in patients.columns:
            return timeline

        admit_map = dict(
            zip(
                patients["patient_id"],
                pd.to_datetime(patients["admission_time"], format="ISO8601"),
            )
        )
        timeline["hours_since_admission"] = timeline.apply(
            lambda row: (
                (row["timestamp"] - admit_map.get(row["patient_id"], row["timestamp"]))
                .total_seconds() / 3600
                if row["patient_id"] in admit_map
                else 0
            ),
            axis=1,
        )
        return timeline
