"""
Organ scores, contradiction alerts, and clinical scoring domain models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class OrganSystem(str, Enum):
    """Organ systems tracked by MORS."""
    CARDIAC = "cardiac"
    RESPIRATORY = "respiratory"
    RENAL = "renal"
    INFLAMMATORY = "inflammatory"


class TrendDirection(str, Enum):
    """Direction of score change."""
    IMPROVING = "improving"
    STABLE = "stable"
    WORSENING = "worsening"


class OrganScore(BaseModel):
    """Score for a single organ system at a point in time."""
    patient_id: str
    timestamp: datetime
    organ_system: OrganSystem
    score: float = Field(..., ge=0, le=100, description="Reserve score 0-100")
    direction: TrendDirection = Field(default=TrendDirection.STABLE)
    velocity: float = Field(default=0.0, description="Rate of change (points/hour)")
    components: dict[str, float] = Field(
        default_factory=dict,
        description="Individual component values that make up the score",
    )

    @property
    def is_critical(self) -> bool:
        """Score below 30 with worsening trend is critical."""
        return self.score < 30 and self.direction == TrendDirection.WORSENING

    @property
    def is_concerning(self) -> bool:
        """Score below 50 or actively worsening."""
        return self.score < 50 or self.direction == TrendDirection.WORSENING


class GlobalReserveIndex(BaseModel):
    """Global Reserve Index — weighted harmonic mean of organ scores."""
    patient_id: str
    timestamp: datetime
    gri_score: float = Field(..., ge=0, le=100)
    organ_scores: dict[OrganSystem, float] = Field(
        default_factory=dict,
        description="Individual organ scores at this timestamp",
    )
    weakest_system: OrganSystem | None = Field(
        default=None,
        description="The organ system with the lowest score",
    )
    direction: TrendDirection = Field(default=TrendDirection.STABLE)


class ContradictionSeverity(str, Enum):
    """Severity levels for clinical contradictions."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ContradictionAlert(BaseModel):
    """Alert generated when note claims contradict objective data."""
    patient_id: str
    timestamp: datetime
    severity: ContradictionSeverity
    note_claim: str = Field(..., description="What the note states")
    objective_finding: str = Field(..., description="What the data shows")
    organ_system: OrganSystem | None = Field(
        default=None,
        description="Affected organ system (if applicable)",
    )
    note_assessment: TrendDirection = Field(
        ..., description="Trend claimed in note"
    )
    objective_trend: TrendDirection = Field(
        ..., description="Actual trend from data"
    )
    risk_uplift: float = Field(
        default=0.0,
        ge=0,
        le=1,
        description="Additional risk probability from this contradiction (0-1)",
    )
    evidence: dict[str, str] = Field(
        default_factory=dict,
        description="Supporting evidence key-value pairs",
    )

    @property
    def severity_score(self) -> int:
        """Numeric severity score (1-4)."""
        return {
            ContradictionSeverity.LOW: 1,
            ContradictionSeverity.MEDIUM: 2,
            ContradictionSeverity.HIGH: 3,
            ContradictionSeverity.CRITICAL: 4,
        }[self.severity]
