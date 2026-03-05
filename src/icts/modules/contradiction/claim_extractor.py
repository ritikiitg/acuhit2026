"""
Clinical Claim Extractor — NLP pipeline for extracting assessment claims from notes.

Extracts structured claims like:
  "Patient is [IMPROVING/STABLE/WORSENING] regarding [SYSTEM/GENERAL]"
from free-text clinical notes using rule-based pattern matching.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

from icts.domain.scores import OrganSystem, TrendDirection
from icts.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ClinicalClaim:
    """A structured claim extracted from a clinical note."""
    patient_id: str
    timestamp: str
    assessment: TrendDirection
    organ_system: OrganSystem | None = None
    claim_text: str = ""
    confidence: float = 1.0  # Reduced for hedging language
    is_hedged: bool = False


# ── Pattern definitions ──────────────────────────────────────────────────────

# Patterns indicating improvement
IMPROVING_PATTERNS = [
    r"\b(?:improv|better|recover|resolv|normaliz|stabiliz|progress|respond)\w*\b",
    r"\btrending\s+(?:toward|towards)\s+normal\b",
    r"\b(?:step|stepping)\s+down\b",
    r"\b(?:discharg|wean|extubat)\w*\b",
    r"\b(?:good|positive)\s+(?:response|progress|outcome)\b",
]

# Patterns indicating stability
STABLE_PATTERNS = [
    r"\bstable\b",
    r"\bunchanged\b",
    r"\bno\s+(?:acute|significant|new)\s+(?:change|finding|concern)\b",
    r"\bmaintain\w*\s+current\b",
    r"\bcontinue\s+(?:current|present)\b",
    r"\bin\s+good\s+(?:condition|spirits)\b",
    r"\bcomfortable\b",
    r"\btolerat\w+\b",
    r"\bdoing\s+well\b",
]

# Patterns indicating worsening
WORSENING_PATTERNS = [
    r"\b(?:worsen|deteriorat|declin|decompens)\w*\b",
    r"\b(?:increas|rising|elevat)\w*\s+(?:concern|risk|demand|need|support)\b",
    r"\b(?:new|develop)\w*\s+(?:onset|fever|infection|complication)\b",
    r"\b(?:fail|failure|shock|crisis|critical)\b",
    r"\b(?:escalat|intensif|urgent)\w*\b",
    r"\b(?:unstable|hemodynamic\s+instability)\b",
]

# Hedging language (reduces confidence)
HEDGING_PATTERNS = [
    r"\b(?:likely|possibly|perhaps|may|might|appears?|seems?)\b",
    r"\b(?:cannot\s+rule\s+out|uncertain|unclear|questionable)\b",
    r"\b(?:suggestive|consistent\s+with|could\s+be)\b",
]

# Organ system mentions
ORGAN_PATTERNS = {
    OrganSystem.CARDIAC: r"\b(?:cardiac|heart|hemodynamic|cardio|cardiovascular|coronary)\b",
    OrganSystem.RESPIRATORY: r"\b(?:respiratory|pulmonary|lung|oxygen|ventilat|breath)\b",
    OrganSystem.RENAL: r"\b(?:renal|kidney|nephro|creatinine|urine|urinary)\b",
    OrganSystem.INFLAMMATORY: r"\b(?:inflam|infect|sepsis|septic|fever|febrile)\b",
}


class ClaimExtractor:
    """Extract clinical assessment claims from free-text notes.

    Uses rule-based NLP pattern matching to identify:
    1. The assessment direction (improving/stable/worsening)
    2. Which organ system is referenced (if any)
    3. The confidence level (reduced for hedging language)
    """

    def extract_claims(self, notes: pd.DataFrame) -> list[ClinicalClaim]:
        """Extract all claims from a set of clinical notes.

        Args:
            notes: DataFrame with columns: patient_id, timestamp, text.

        Returns:
            List of ClinicalClaim objects.
        """
        claims = []

        for _, row in notes.iterrows():
            patient_id = row["patient_id"]
            raw_ts = row["timestamp"]
            # Skip notes with missing/NaT timestamps
            if pd.isna(raw_ts):
                continue
            timestamp = str(raw_ts)
            text = row.get("text", "")

            if not text or len(text) < 5:
                continue

            note_claims = self._extract_from_text(patient_id, timestamp, text)
            claims.extend(note_claims)

        logger.info("claims_extracted", total_claims=len(claims))
        return claims

    def _extract_from_text(
        self, patient_id: str, timestamp: str, text: str
    ) -> list[ClinicalClaim]:
        """Extract claims from a single note text."""
        claims = []
        text_lower = text.lower()

        # Detect hedging
        is_hedged = any(
            re.search(pattern, text_lower) for pattern in HEDGING_PATTERNS
        )
        confidence = 0.6 if is_hedged else 1.0

        # Detect organ system
        organ_system = self._detect_organ_system(text_lower)

        # Check for each assessment type
        for pattern in IMPROVING_PATTERNS:
            match = re.search(pattern, text_lower)
            if match:
                claims.append(ClinicalClaim(
                    patient_id=patient_id,
                    timestamp=timestamp,
                    assessment=TrendDirection.IMPROVING,
                    organ_system=organ_system,
                    claim_text=self._extract_context(text, match),
                    confidence=confidence,
                    is_hedged=is_hedged,
                ))
                break  # One assessment per note

        if not claims:
            for pattern in WORSENING_PATTERNS:
                match = re.search(pattern, text_lower)
                if match:
                    claims.append(ClinicalClaim(
                        patient_id=patient_id,
                        timestamp=timestamp,
                        assessment=TrendDirection.WORSENING,
                        organ_system=organ_system,
                        claim_text=self._extract_context(text, match),
                        confidence=confidence,
                        is_hedged=is_hedged,
                    ))
                    break

        if not claims:
            for pattern in STABLE_PATTERNS:
                match = re.search(pattern, text_lower)
                if match:
                    claims.append(ClinicalClaim(
                        patient_id=patient_id,
                        timestamp=timestamp,
                        assessment=TrendDirection.STABLE,
                        organ_system=organ_system,
                        claim_text=self._extract_context(text, match),
                        confidence=confidence,
                        is_hedged=is_hedged,
                    ))
                    break

        return claims

    def _detect_organ_system(self, text: str) -> OrganSystem | None:
        """Detect which organ system is mentioned in the text."""
        for system, pattern in ORGAN_PATTERNS.items():
            if re.search(pattern, text):
                return system
        return None

    @staticmethod
    def _extract_context(text: str, match: re.Match) -> str:
        """Extract surrounding context for the matched pattern."""
        start = max(0, match.start() - 30)
        end = min(len(text), match.end() + 30)
        context = text[start:end].strip()
        if start > 0:
            context = "..." + context
        if end < len(text):
            context = context + "..."
        return context
