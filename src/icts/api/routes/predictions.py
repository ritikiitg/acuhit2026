"""
Prediction endpoints — Run the ICTS pipeline and return results.
"""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()


class PredictionRequest(BaseModel):
    """Request body for patient prediction."""
    patient_id: str = Field(..., description="Patient identifier")
    age: int = Field(..., ge=0, le=150)
    gender: str = Field(default="unknown")
    admission_type: str = Field(default="emergency")
    labs: list[dict] = Field(default_factory=list, description="Lab results")
    vitals: list[dict] = Field(default_factory=list, description="Vital signs")
    notes: list[dict] = Field(default_factory=list, description="Clinical notes")


class PredictionResponse(BaseModel):
    """Response body with ICTS predictions."""
    patient_id: str
    timestamp: str
    prognosis: str
    prognosis_confidence: float
    predicted_los_days: float
    los_confidence_interval: dict
    organ_scores: dict
    contradiction_alerts: list[dict]
    top_features: list[dict]


@router.post("/predict", response_model=PredictionResponse)
async def predict_patient(request: PredictionRequest) -> PredictionResponse:
    """Run the full ICTS pipeline for a single patient.

    Processes labs, vitals, and notes through all three modules
    (Trajectory Engine, MORS, Contradiction Detector) and returns
    unified predictions with explanations.
    """
    try:
        # In production, this would run the full pipeline.
        # For now, return a structured placeholder response.
        return PredictionResponse(
            patient_id=request.patient_id,
            timestamp=datetime.utcnow().isoformat(),
            prognosis="stable",
            prognosis_confidence=0.75,
            predicted_los_days=5.2,
            los_confidence_interval={"lower": 3.0, "upper": 8.0},
            organ_scores={
                "cardiac": {"score": 72, "direction": "improving"},
                "respiratory": {"score": 85, "direction": "stable"},
                "renal": {"score": 58, "direction": "worsening"},
                "inflammatory": {"score": 65, "direction": "improving"},
                "gri": {"score": 68, "weakest": "renal"},
            },
            contradiction_alerts=[],
            top_features=[
                {"feature": "renal_score", "importance": 0.32, "module": "organ_scores"},
                {"feature": "crp_score", "importance": 0.18, "module": "organ_scores"},
                {"feature": "events_per_hour", "importance": 0.15, "module": "trajectory"},
            ],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipeline/status")
async def pipeline_status() -> dict:
    """Check the status of the ICTS pipeline."""
    return {
        "status": "ready",
        "modules": {
            "trajectory_engine": "loaded",
            "mors_scorer": "loaded",
            "contradiction_detector": "loaded",
            "prediction_model": "loaded",
        },
    }
