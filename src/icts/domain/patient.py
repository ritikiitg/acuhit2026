"""
Patient and Admission domain models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class Gender(str, Enum):
    """Patient gender."""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNKNOWN = "unknown"


class AdmissionType(str, Enum):
    """Type of hospital admission."""
    EMERGENCY = "emergency"
    ELECTIVE = "elective"
    URGENT = "urgent"
    TRANSFER = "transfer"


class DischargeStatus(str, Enum):
    """Patient discharge outcome."""
    ALIVE = "alive"
    DECEASED = "deceased"
    TRANSFERRED = "transferred"
    UNKNOWN = "unknown"


class Patient(BaseModel):
    """Core patient model."""
    patient_id: str = Field(..., description="Unique patient identifier")
    age: int = Field(..., ge=0, le=150, description="Patient age in years")
    gender: Gender = Field(default=Gender.UNKNOWN)
    admission_type: AdmissionType = Field(default=AdmissionType.EMERGENCY)
    admission_time: datetime = Field(..., description="Admission timestamp")
    discharge_time: datetime | None = Field(default=None, description="Discharge timestamp")
    discharge_status: DischargeStatus = Field(default=DischargeStatus.UNKNOWN)
    primary_diagnosis: str | None = Field(default=None, description="Primary diagnosis text")
    comorbidities: list[str] = Field(default_factory=list)

    @property
    def length_of_stay_hours(self) -> float | None:
        """Calculate LOS in hours if discharge time is available."""
        if self.discharge_time is None:
            return None
        delta = self.discharge_time - self.admission_time
        return delta.total_seconds() / 3600

    @property
    def length_of_stay_days(self) -> float | None:
        """Calculate LOS in days."""
        hours = self.length_of_stay_hours
        return hours / 24 if hours is not None else None
