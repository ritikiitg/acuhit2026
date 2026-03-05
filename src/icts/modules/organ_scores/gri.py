"""
Global Reserve Index (GRI) Calculator.

Computes a single global health score from the 4 organ system scores
using a weighted harmonic mean. The harmonic mean is chosen because
it penalizes when ANY single system is failing — clinically correct
since one failing organ drags down the entire prognosis.
"""

from __future__ import annotations

import numpy as np

from icts.domain.scores import GlobalReserveIndex, OrganSystem, TrendDirection
from icts.logging import get_logger

logger = get_logger(__name__)

# Default weights for each organ system
DEFAULT_WEIGHTS: dict[OrganSystem, float] = {
    OrganSystem.CARDIAC: 0.30,
    OrganSystem.RESPIRATORY: 0.25,
    OrganSystem.RENAL: 0.25,
    OrganSystem.INFLAMMATORY: 0.20,
}


def compute_gri(
    organ_scores: dict[OrganSystem, dict],
    patient_id: str,
    timestamp: str | None = None,
    weights: dict[OrganSystem, float] | None = None,
) -> GlobalReserveIndex:
    """Compute the Global Reserve Index from individual organ scores.

    Uses weighted harmonic mean:
        GRI = (Σ wᵢ) / (Σ wᵢ/sᵢ)

    This ensures that a single critically low score dominates
    the output — matching clinical reality where one failing
    organ system can be life-threatening regardless of others.

    Args:
        organ_scores: Dict mapping OrganSystem to score dicts.
        patient_id: Patient identifier.
        timestamp: Optional timestamp for the GRI calculation.
        weights: Optional custom weights per organ system.

    Returns:
        GlobalReserveIndex model instance.
    """
    from datetime import datetime

    w = weights or DEFAULT_WEIGHTS
    ts = datetime.fromisoformat(timestamp) if timestamp else datetime.utcnow()

    # Extract scores per system
    scores_map: dict[OrganSystem, float] = {}
    for system, data in organ_scores.items():
        scores_map[system] = data.get("score", 50.0)

    # Weighted harmonic mean
    numerator = 0.0
    denominator = 0.0
    for system, weight in w.items():
        score = scores_map.get(system, 50.0)
        # Avoid division by zero — floor at 1.0
        safe_score = max(score, 1.0)
        numerator += weight
        denominator += weight / safe_score

    gri_score = numerator / denominator if denominator > 0 else 50.0

    # Find weakest system
    weakest = min(scores_map, key=lambda s: scores_map[s]) if scores_map else None

    # Determine overall direction
    directions = [data.get("direction", TrendDirection.STABLE) for data in organ_scores.values()]
    if any(d == TrendDirection.WORSENING for d in directions):
        direction = TrendDirection.WORSENING
    elif all(d == TrendDirection.IMPROVING for d in directions):
        direction = TrendDirection.IMPROVING
    else:
        direction = TrendDirection.STABLE

    gri = GlobalReserveIndex(
        patient_id=patient_id,
        timestamp=ts,
        gri_score=round(gri_score, 1),
        organ_scores=scores_map,
        weakest_system=weakest,
        direction=direction,
    )

    logger.debug(
        "gri_computed",
        patient_id=patient_id,
        gri=gri.gri_score,
        weakest=weakest.value if weakest else "none",
    )

    return gri
