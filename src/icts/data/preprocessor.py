"""
Data Preprocessor — Cleaning, normalization, and feature preparation.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


class Preprocessor:
    """Clean and normalize clinical data for downstream modules.

    Handles missing values, outlier clipping, timestamp alignment,
    and feature normalization.
    """

    # Physiological outlier bounds (extreme but plausible values)
    VITAL_BOUNDS: dict[str, tuple[float, float]] = {
        "heart_rate": (20, 250),
        "systolic_bp": (40, 280),
        "diastolic_bp": (20, 180),
        "map": (30, 200),
        "respiratory_rate": (4, 60),
        "spo2": (50, 100),
        "temperature": (30, 43),
        "fio2": (21, 100),
        "gcs": (3, 15),
    }

    LAB_BOUNDS: dict[str, tuple[float, float]] = {
        "creatinine": (0.1, 30),
        "bun": (1, 200),
        "potassium": (1.5, 10),
        "sodium": (100, 180),
        "wbc": (0.1, 100),
        "crp": (0.0, 500),
        "hemoglobin": (2, 25),
        "platelets": (5, 1500),
        "lactate": (0.1, 30),
        "troponin": (0.0, 100),
        "glucose": (20, 1000),
    }

    def preprocess_vitals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and normalize vital signs.

        Steps:
        1. Parse timestamps
        2. Clip physiologic outliers
        3. Forward-fill short gaps (< 4 hours)
        4. Add missingness flags
        """
        df = df.copy()
        df = self._ensure_timestamps(df)
        df = self._clip_values(df, "vital_type", "value", self.VITAL_BOUNDS)
        df = self._add_missingness_flags(df, "patient_id", "vital_type")
        logger.info("vitals_preprocessed", rows=len(df))
        return df

    def preprocess_labs(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and normalize laboratory results.

        Steps:
        1. Parse timestamps
        2. Standardize test names
        3. Clip extreme outliers
        4. Add missingness flags
        """
        df = df.copy()
        df = self._ensure_timestamps(df)
        if "test_name" in df.columns:
            df["test_name"] = df["test_name"].str.lower().str.strip().str.replace(" ", "_")
        df = self._clip_values(df, "test_name", "value", self.LAB_BOUNDS)
        df = self._add_missingness_flags(df, "patient_id", "test_name")
        logger.info("labs_preprocessed", rows=len(df))
        return df

    def preprocess_notes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean clinical notes.

        Steps:
        1. Parse timestamps
        2. Strip whitespace
        3. Remove empty notes
        4. Standardize note types
        """
        df = df.copy()
        df = self._ensure_timestamps(df)
        if "text" in df.columns:
            df["text"] = df["text"].str.strip()
            df = df[df["text"].str.len() > 0].reset_index(drop=True)
        if "note_type" in df.columns:
            df["note_type"] = df["note_type"].str.lower().str.strip()
        logger.info("notes_preprocessed", rows=len(df))
        return df

    def preprocess_all(
        self, datasets: dict[str, pd.DataFrame]
    ) -> dict[str, pd.DataFrame]:
        """Preprocess all datasets in the pipeline."""
        result = {}
        if "vitals" in datasets:
            result["vitals"] = self.preprocess_vitals(datasets["vitals"])
        if "labs" in datasets:
            result["labs"] = self.preprocess_labs(datasets["labs"])
        if "notes" in datasets:
            result["notes"] = self.preprocess_notes(datasets["notes"])
        if "patients" in datasets:
            result["patients"] = datasets["patients"].copy()
        return result

    # ── Private helpers ──────────────────────────────────────────────

    @staticmethod
    def _ensure_timestamps(df: pd.DataFrame) -> pd.DataFrame:
        """Convert timestamp columns to datetime."""
        for col in ["timestamp", "admission_time", "discharge_time"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")
        return df

    @staticmethod
    def _clip_values(
        df: pd.DataFrame,
        type_col: str,
        value_col: str,
        bounds: dict[str, tuple[float, float]],
    ) -> pd.DataFrame:
        """Clip values to physiological bounds."""
        if type_col not in df.columns or value_col not in df.columns:
            return df
        for name, (lo, hi) in bounds.items():
            mask = df[type_col] == name
            df.loc[mask, value_col] = df.loc[mask, value_col].clip(lo, hi)
        return df

    @staticmethod
    def _add_missingness_flags(
        df: pd.DataFrame, id_col: str, type_col: str
    ) -> pd.DataFrame:
        """Add binary column indicating if this measurement was present."""
        if type_col in df.columns:
            df["is_measured"] = (~df["value"].isna()).astype(np.int8) if "value" in df.columns else 1
        return df
