"""
Laboratory result domain models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class LabCategory(str, Enum):
    """Laboratory test categories mapped to organ systems."""
    RENAL = "renal"             # Creatinine, BUN, electrolytes
    CARDIAC = "cardiac"         # Troponin, BNP, lactate
    INFLAMMATORY = "inflammatory"  # CRP, PCT, WBC
    HEPATIC = "hepatic"         # ALT, AST, bilirubin
    HEMATOLOGIC = "hematologic" # Hemoglobin, platelets, coagulation
    METABOLIC = "metabolic"     # Glucose, HbA1c
    OTHER = "other"


# Mapping of common lab names to categories
LAB_CATEGORY_MAP: dict[str, LabCategory] = {
    # Renal
    "creatinine": LabCategory.RENAL,
    "bun": LabCategory.RENAL,
    "urea": LabCategory.RENAL,
    "potassium": LabCategory.RENAL,
    "sodium": LabCategory.RENAL,
    "gfr": LabCategory.RENAL,
    # Cardiac
    "troponin": LabCategory.CARDIAC,
    "bnp": LabCategory.CARDIAC,
    "lactate": LabCategory.CARDIAC,
    "ck_mb": LabCategory.CARDIAC,
    # Inflammatory
    "crp": LabCategory.INFLAMMATORY,
    "pct": LabCategory.INFLAMMATORY,
    "procalcitonin": LabCategory.INFLAMMATORY,
    "wbc": LabCategory.INFLAMMATORY,
    "white_blood_cells": LabCategory.INFLAMMATORY,
    "neutrophils": LabCategory.INFLAMMATORY,
    "esr": LabCategory.INFLAMMATORY,
    # Hepatic
    "alt": LabCategory.HEPATIC,
    "ast": LabCategory.HEPATIC,
    "bilirubin": LabCategory.HEPATIC,
    "albumin": LabCategory.HEPATIC,
    # Hematologic
    "hemoglobin": LabCategory.HEMATOLOGIC,
    "hematocrit": LabCategory.HEMATOLOGIC,
    "platelets": LabCategory.HEMATOLOGIC,
    "inr": LabCategory.HEMATOLOGIC,
    # Metabolic
    "glucose": LabCategory.METABOLIC,
}


class LabResult(BaseModel):
    """Single laboratory test result."""
    patient_id: str = Field(..., description="Patient identifier")
    timestamp: datetime = Field(..., description="Time of lab collection")
    test_name: str = Field(..., description="Standardized test name")
    value: float = Field(..., description="Numeric result value")
    unit: str = Field(default="", description="Unit of measurement")
    reference_low: float | None = Field(default=None, description="Lower reference range")
    reference_high: float | None = Field(default=None, description="Upper reference range")

    @property
    def category(self) -> LabCategory:
        """Auto-categorize based on test name."""
        normalized = self.test_name.lower().strip().replace(" ", "_")
        return LAB_CATEGORY_MAP.get(normalized, LabCategory.OTHER)

    @property
    def is_abnormal(self) -> bool | None:
        """Check if value is outside reference range."""
        if self.reference_low is not None and self.value < self.reference_low:
            return True
        if self.reference_high is not None and self.value > self.reference_high:
            return True
        if self.reference_low is not None or self.reference_high is not None:
            return False
        return None  # Cannot determine without reference range

    @property
    def deviation_ratio(self) -> float | None:
        """How far outside reference range (0 = normal, >0 = abnormal)."""
        if self.reference_low is None or self.reference_high is None:
            return None
        mid = (self.reference_low + self.reference_high) / 2
        span = (self.reference_high - self.reference_low) / 2
        if span == 0:
            return 0.0
        return max(0.0, (abs(self.value - mid) - span) / span)
