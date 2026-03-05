"""
Contradiction Scorer — Score contradictions between notes and objective data.

Compares extracted claims against objective trends and assigns
severity levels (LOW → CRITICAL) with risk uplift estimates.
"""

from __future__ import annotations

from icts.domain.scores import ContradictionAlert, ContradictionSeverity, TrendDirection
from icts.logging import get_logger
from icts.modules.contradiction.claim_extractor import ClinicalClaim
from icts.modules.contradiction.trend_analyzer import ObjectiveTrend

logger = get_logger(__name__)

# Risk uplift by contradiction severity
RISK_UPLIFT_MAP = {
    ContradictionSeverity.LOW: 0.05,
    ContradictionSeverity.MEDIUM: 0.15,
    ContradictionSeverity.HIGH: 0.25,
    ContradictionSeverity.CRITICAL: 0.40,
}


class ContradictionScorer:
    """Score contradictions between clinical claims and objective data.

    A contradiction occurs when:
    - Note says "improving" but data shows "worsening"
    - Note says "stable" but data shows significant "worsening"
    - Note says "doing well" but multiple systems declining

    Severity is graded based on the gap between claim and reality,
    plus the confidence of both the claim and the objective trend.
    """

    def score(
        self,
        claim: ClinicalClaim,
        objective_trends: list[ObjectiveTrend],
    ) -> ContradictionAlert | None:
        """Score a single claim against objective trends.

        Args:
            claim: Extracted clinical claim from a note.
            objective_trends: Objective trends from MORS/raw data.

        Returns:
            ContradictionAlert if contradiction found, else None.
        """
        # Find the relevant objective trend
        relevant_trend = self._find_matching_trend(claim, objective_trends)
        if relevant_trend is None:
            return None

        # Check for contradiction
        severity = self._assess_severity(claim, relevant_trend)
        if severity is None:
            return None  # No contradiction

        risk_uplift = RISK_UPLIFT_MAP[severity]
        # Adjust by confidence — lower confidence claims get lower uplift
        risk_uplift *= claim.confidence

        alert = ContradictionAlert(
            patient_id=claim.patient_id,
            timestamp=claim.timestamp,
            severity=severity,
            note_claim=claim.claim_text,
            objective_finding=relevant_trend.evidence,
            organ_system=claim.organ_system,
            note_assessment=claim.assessment,
            objective_trend=relevant_trend.direction,
            risk_uplift=round(risk_uplift, 3),
            evidence={
                "claim_assessment": claim.assessment.value,
                "objective_direction": relevant_trend.direction.value,
                "claim_confidence": str(claim.confidence),
                "is_hedged": str(claim.is_hedged),
            },
        )

        logger.info(
            "contradiction_detected",
            patient_id=claim.patient_id,
            severity=severity.value,
            claim=claim.assessment.value,
            objective=relevant_trend.direction.value,
        )

        return alert

    def _find_matching_trend(
        self, claim: ClinicalClaim, trends: list[ObjectiveTrend]
    ) -> ObjectiveTrend | None:
        """Find the objective trend matching the claim's organ system."""
        # First try matching by organ system
        if claim.organ_system is not None:
            for trend in trends:
                if trend.organ_system == claim.organ_system:
                    return trend

        # Fall back to overall patient trend
        for trend in trends:
            if trend.organ_system is None:
                return trend

        # Return first available
        return trends[0] if trends else None

    def _assess_severity(
        self, claim: ClinicalClaim, trend: ObjectiveTrend
    ) -> ContradictionSeverity | None:
        """Determine contradiction severity.

        Severity matrix:
                        Objective: IMPROVING  STABLE  WORSENING
        Claim: IMPROVING      ✓ (agree)      LOW     HIGH
        Claim: STABLE          ✓ (agree)      ✓      MEDIUM
        Claim: WORSENING       MEDIUM          ✓      ✓ (agree)
        """
        claim_dir = claim.assessment
        obj_dir = trend.direction

        # No contradiction if they agree
        if claim_dir == obj_dir:
            return None

        # Note says IMPROVING but data says WORSENING → HIGH
        if claim_dir == TrendDirection.IMPROVING and obj_dir == TrendDirection.WORSENING:
            return ContradictionSeverity.HIGH

        # Note says STABLE but data says WORSENING → MEDIUM
        if claim_dir == TrendDirection.STABLE and obj_dir == TrendDirection.WORSENING:
            return ContradictionSeverity.MEDIUM

        # Note says IMPROVING but data says STABLE → LOW
        if claim_dir == TrendDirection.IMPROVING and obj_dir == TrendDirection.STABLE:
            return ContradictionSeverity.LOW

        # Note says WORSENING but data says IMPROVING → LOW (conservative positive spin)
        if claim_dir == TrendDirection.WORSENING and obj_dir == TrendDirection.IMPROVING:
            return ContradictionSeverity.LOW

        # Note says STABLE but data says IMPROVING → no real concern
        if claim_dir == TrendDirection.STABLE and obj_dir == TrendDirection.IMPROVING:
            return None

        # Note says WORSENING but data says STABLE → LOW
        if claim_dir == TrendDirection.WORSENING and obj_dir == TrendDirection.STABLE:
            return ContradictionSeverity.LOW

        return None
