"""
Data Validators — Quality checks for clinical data integrity.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ValidationResult:
    """Result of a data validation check."""
    is_valid: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    stats: dict[str, int | float] = field(default_factory=dict)

    def add_error(self, message: str) -> None:
        self.errors.append(message)
        self.is_valid = False

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)

    def __str__(self) -> str:
        status = "VALID" if self.is_valid else "INVALID"
        lines = [f"Validation: {status}"]
        for e in self.errors:
            lines.append(f"  ❌ {e}")
        for w in self.warnings:
            lines.append(f"  ⚠️  {w}")
        return "\n".join(lines)


class DataValidator:
    """Validate clinical data quality and integrity."""

    def validate_patients(self, df: pd.DataFrame) -> ValidationResult:
        """Validate patient demographics data."""
        result = ValidationResult()
        result.stats["total_patients"] = len(df)

        if df.empty:
            result.add_error("Patient dataframe is empty")
            return result

        # Required columns
        required = ["patient_id"]
        self._check_required_columns(df, required, result)

        # Check for duplicates
        if "patient_id" in df.columns:
            dups = df["patient_id"].duplicated().sum()
            if dups > 0:
                result.add_warning(f"{dups} duplicate patient IDs found")

        # Check ages
        if "age" in df.columns:
            invalid_ages = ((df["age"] < 0) | (df["age"] > 150)).sum()
            if invalid_ages > 0:
                result.add_warning(f"{invalid_ages} patients with invalid age")

        logger.info("patients_validated", **result.stats)
        return result

    def validate_labs(self, df: pd.DataFrame) -> ValidationResult:
        """Validate laboratory results data."""
        result = ValidationResult()
        result.stats["total_records"] = len(df)

        if df.empty:
            result.add_error("Labs dataframe is empty")
            return result

        required = ["patient_id", "timestamp", "test_name", "value"]
        self._check_required_columns(df, required, result)

        # Check for NaN values
        if "value" in df.columns:
            nan_count = df["value"].isna().sum()
            nan_pct = nan_count / len(df) * 100
            result.stats["nan_values_pct"] = round(nan_pct, 1)
            if nan_pct > 50:
                result.add_warning(f"{nan_pct:.1f}% of lab values are NaN")

        # Check negative values
        if "value" in df.columns:
            neg_count = (df["value"] < 0).sum()
            if neg_count > 0:
                result.add_warning(f"{neg_count} negative lab values found")

        logger.info("labs_validated", **result.stats)
        return result

    def validate_vitals(self, df: pd.DataFrame) -> ValidationResult:
        """Validate vital signs data."""
        result = ValidationResult()
        result.stats["total_records"] = len(df)

        if df.empty:
            result.add_error("Vitals dataframe is empty")
            return result

        required = ["patient_id", "timestamp", "vital_type", "value"]
        self._check_required_columns(df, required, result)

        logger.info("vitals_validated", **result.stats)
        return result

    def validate_notes(self, df: pd.DataFrame) -> ValidationResult:
        """Validate clinical notes data."""
        result = ValidationResult()
        result.stats["total_records"] = len(df)

        if df.empty:
            result.add_error("Notes dataframe is empty")
            return result

        required = ["patient_id", "timestamp", "text"]
        self._check_required_columns(df, required, result)

        # Check for very short notes
        if "text" in df.columns:
            short_notes = (df["text"].str.len() < 10).sum()
            if short_notes > 0:
                result.add_warning(f"{short_notes} notes with <10 characters")

        logger.info("notes_validated", **result.stats)
        return result

    def validate_all(
        self, datasets: dict[str, pd.DataFrame]
    ) -> dict[str, ValidationResult]:
        """Run all validations and return results."""
        results = {}
        for name, validator in [
            ("patients", self.validate_patients),
            ("labs", self.validate_labs),
            ("vitals", self.validate_vitals),
            ("notes", self.validate_notes),
        ]:
            if name in datasets:
                results[name] = validator(datasets[name])
        return results

    @staticmethod
    def _check_required_columns(
        df: pd.DataFrame, required: list[str], result: ValidationResult
    ) -> None:
        """Check that required columns exist."""
        missing = [col for col in required if col not in df.columns]
        if missing:
            result.add_error(f"Missing required columns: {missing}")
