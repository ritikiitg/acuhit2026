"""
Clinical notes domain models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class NoteType(str, Enum):
    """Types of clinical notes."""
    PHYSICIAN = "physician"
    NURSING = "nursing"
    DISCHARGE = "discharge"
    CONSULTATION = "consultation"
    PROCEDURE = "procedure"
    RADIOLOGY = "radiology"
    EPIKRIZ = "epikriz"  # Discharge summary (Turkish medical term)
    OTHER = "other"


class ClinicalNote(BaseModel):
    """Single clinical note entry."""
    patient_id: str = Field(..., description="Patient identifier")
    timestamp: datetime = Field(..., description="Note creation timestamp")
    note_type: NoteType = Field(default=NoteType.OTHER, description="Type of clinical note")
    text: str = Field(..., min_length=1, description="Note text content")
    author: str | None = Field(default=None, description="Note author/clinician")

    @property
    def word_count(self) -> int:
        """Count words in the note."""
        return len(self.text.split())

    @property
    def is_discharge_related(self) -> bool:
        """Check if this is a discharge-type note."""
        return self.note_type in (NoteType.DISCHARGE, NoteType.EPIKRIZ)
