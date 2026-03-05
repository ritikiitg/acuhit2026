"""
Vital signs domain models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class VitalType(str, Enum):
    """Types of vital sign measurements."""
    HEART_RATE = "heart_rate"
    SYSTOLIC_BP = "systolic_bp"
    DIASTOLIC_BP = "diastolic_bp"
    MEAN_ARTERIAL_PRESSURE = "map"
    RESPIRATORY_RATE = "respiratory_rate"
    SPO2 = "spo2"
    TEMPERATURE = "temperature"
    FIO2 = "fio2"
    GCS = "gcs"  # Glasgow Coma Scale


# Normal ranges for vital signs
VITAL_NORMAL_RANGES: dict[VitalType, tuple[float, float]] = {
    VitalType.HEART_RATE: (60.0, 100.0),
    VitalType.SYSTOLIC_BP: (90.0, 140.0),
    VitalType.DIASTOLIC_BP: (60.0, 90.0),
    VitalType.MEAN_ARTERIAL_PRESSURE: (65.0, 110.0),
    VitalType.RESPIRATORY_RATE: (12.0, 20.0),
    VitalType.SPO2: (95.0, 100.0),
    VitalType.TEMPERATURE: (36.1, 37.8),
    VitalType.FIO2: (21.0, 21.0),  # Room air
    VitalType.GCS: (15.0, 15.0),
}


class VitalSign(BaseModel):
    """Single vital sign measurement."""
    patient_id: str = Field(..., description="Patient identifier")
    timestamp: datetime = Field(..., description="Measurement timestamp")
    vital_type: VitalType = Field(..., description="Type of vital sign")
    value: float = Field(..., description="Measured value")

    @property
    def normal_range(self) -> tuple[float, float] | None:
        """Get normal range for this vital type."""
        return VITAL_NORMAL_RANGES.get(self.vital_type)

    @property
    def is_abnormal(self) -> bool | None:
        """Check if value is outside normal range."""
        normal = self.normal_range
        if normal is None:
            return None
        return self.value < normal[0] or self.value > normal[1]

    @property
    def severity(self) -> float:
        """
        Calculate severity of abnormality (0.0 = normal, higher = worse).
        Uses distance from normal range normalized by range width.
        """
        normal = self.normal_range
        if normal is None:
            return 0.0
        low, high = normal
        span = high - low if high != low else 1.0
        if self.value < low:
            return (low - self.value) / span
        if self.value > high:
            return (self.value - high) / span
        return 0.0
