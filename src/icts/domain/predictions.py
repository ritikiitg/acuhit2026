"""
Prediction output domain models.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class PrognosisOutcome(str, Enum):
    """Predicted patient outcome."""
    IMPROVING = "improving"
    STABLE = "stable"
    WORSENING = "worsening"


class PredictionResult(BaseModel):
    """Complete prediction output for a patient."""
    patient_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    # Prognosis
    prognosis: PrognosisOutcome
    prognosis_probabilities: dict[str, float] = Field(
        default_factory=dict,
        description="Probability per outcome class",
    )
    prognosis_confidence: float = Field(..., ge=0, le=1)

    # Length of Stay
    predicted_los_days: float = Field(..., ge=0, description="Predicted remaining LOS in days")
    los_ci_lower: float = Field(..., ge=0, description="Lower bound of 90% CI")
    los_ci_upper: float = Field(..., ge=0, description="Upper bound of 90% CI")

    # Procedures
    predicted_procedures: list[ProcedurePrediction] = Field(default_factory=list)

    # Resource allocation
    resource_forecast: ResourceForecast | None = None

    # Explainability
    top_features: list[FeatureImportance] = Field(
        default_factory=list,
        description="Top contributing features from SHAP",
    )

    @property
    def is_high_risk(self) -> bool:
        """Patient is high risk if worsening with >60% confidence."""
        return (
            self.prognosis == PrognosisOutcome.WORSENING
            and self.prognosis_confidence > 0.6
        )


class ProcedurePrediction(BaseModel):
    """Predicted next procedure/examination."""
    procedure_name: str
    probability: float = Field(..., ge=0, le=1)
    urgency: str = Field(default="routine", description="routine | urgent | emergent")


class ResourceForecast(BaseModel):
    """Ward-level resource demand forecast."""
    horizon_hours: int = Field(default=24, description="Forecast horizon")
    predicted_bed_days: float = Field(default=0.0)
    predicted_nursing_hours: float = Field(default=0.0)
    predicted_procedure_count: int = Field(default=0)


class FeatureImportance(BaseModel):
    """SHAP feature importance entry."""
    feature_name: str
    shap_value: float
    feature_value: float | None = None
    module_source: str = Field(
        default="unknown",
        description="Which ICTS module produced this feature (trajectory/mors/ccd/static)",
    )
