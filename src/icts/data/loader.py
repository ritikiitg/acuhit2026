"""
Data Loader — Load clinical data from CSV/Parquet files.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


class DataLoader:
    """Load and parse clinical datasets from disk.

    Supports CSV and Parquet formats. Automatically detects format
    from file extension.
    """

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir

    def load_patients(self, filename: str = "patients.csv") -> pd.DataFrame:
        """Load patient demographics and admission data."""
        df = self._load_file(filename)
        logger.info("patients_loaded", count=len(df), columns=list(df.columns))
        return df

    def load_labs(self, filename: str = "labs.csv") -> pd.DataFrame:
        """Load laboratory results."""
        df = self._load_file(filename)
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
        logger.info("labs_loaded", count=len(df))
        return df

    def load_vitals(self, filename: str = "vitals.csv") -> pd.DataFrame:
        """Load vital sign measurements."""
        df = self._load_file(filename)
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
        logger.info("vitals_loaded", count=len(df))
        return df

    def load_notes(self, filename: str = "notes.csv") -> pd.DataFrame:
        """Load clinical notes."""
        df = self._load_file(filename)
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
        logger.info("notes_loaded", count=len(df))
        return df

    def load_all(self) -> dict[str, pd.DataFrame]:
        """Load all datasets and return as a dictionary."""
        logger.info("loading_all_datasets", data_dir=str(self.data_dir))
        return {
            "patients": self.load_patients(),
            "labs": self.load_labs(),
            "vitals": self.load_vitals(),
            "notes": self.load_notes(),
        }

    def _load_file(self, filename: str) -> pd.DataFrame:
        """Load a file by detecting format from extension."""
        filepath = self.data_dir / filename
        if not filepath.exists():
            # Try alternative extensions
            for ext in [".csv", ".parquet", ".pkl"]:
                alt_path = filepath.with_suffix(ext)
                if alt_path.exists():
                    filepath = alt_path
                    break
            else:
                raise FileNotFoundError(
                    f"Data file not found: {filepath} "
                    f"(tried .csv, .parquet, .pkl)"
                )

        logger.info("loading_file", path=str(filepath))

        if filepath.suffix == ".parquet":
            return pd.read_parquet(filepath)
        elif filepath.suffix == ".pkl":
            return pd.read_pickle(filepath)
        else:
            return pd.read_csv(filepath)
