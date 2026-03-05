"""
MORS Orchestrator — Main entry point for Module B.

Coordinates all organ scorers and GRI calculation into a single
pipeline step that produces a feature DataFrame for each patient.
"""

from __future__ import annotations

import pandas as pd

from icts.domain.scores import OrganSystem
from icts.logging import get_logger
from icts.modules.organ_scores.cardiac import CardiacScorer
from icts.modules.organ_scores.gri import compute_gri
from icts.modules.organ_scores.inflammatory import InflammatoryScorer
from icts.modules.organ_scores.renal import RenalScorer
from icts.modules.organ_scores.respiratory import RespiratoryScorer

logger = get_logger(__name__)


class MORSScorer:
    """Module B: Multi-Organ Reserve Score (MORS).

    Orchestrates all 4 organ system scorers and computes
    the Global Reserve Index for each patient.
    """

    def __init__(self) -> None:
        self.scorers = {
            OrganSystem.CARDIAC: CardiacScorer(),
            OrganSystem.RESPIRATORY: RespiratoryScorer(),
            OrganSystem.RENAL: RenalScorer(),
            OrganSystem.INFLAMMATORY: InflammatoryScorer(),
        }

    def process(
        self,
        patients: pd.DataFrame,
        labs: pd.DataFrame,
        vitals: pd.DataFrame,
    ) -> pd.DataFrame:
        """Compute MORS scores for all patients.

        Args:
            patients: Patient demographics.
            labs: Preprocessed lab results.
            vitals: Preprocessed vital signs.

        Returns:
            DataFrame with one row per patient, columns for each
            organ score, GRI, trend directions, and velocities.
        """
        logger.info("mors_scoring_start")
        results = []

        for patient_id in patients["patient_id"].unique():
            patient_labs = labs[labs["patient_id"] == patient_id]
            patient_vitals = vitals[vitals["patient_id"] == patient_id]

            row = self._score_patient(patient_id, patient_labs, patient_vitals)
            results.append(row)

        result_df = pd.DataFrame(results)
        logger.info("mors_scoring_complete", patients=len(result_df))
        return result_df

    def _score_patient(
        self, patient_id: str, labs: pd.DataFrame, vitals: pd.DataFrame
    ) -> dict:
        """Score a single patient across all organ systems."""
        row: dict = {"patient_id": patient_id}
        organ_scores: dict[OrganSystem, dict] = {}

        for system, scorer in self.scorers.items():
            result = scorer.compute_score(labs, vitals)
            organ_scores[system] = result

            prefix = system.value
            row[f"{prefix}_score"] = result["score"]
            row[f"{prefix}_direction"] = result["direction"].value
            row[f"{prefix}_velocity"] = result["velocity"]

            # Flatten key components
            for comp_name, comp_value in result.get("components", {}).items():
                row[f"{prefix}_{comp_name}"] = comp_value

        # Compute GRI
        gri = compute_gri(organ_scores, patient_id)
        row["gri_score"] = gri.gri_score
        row["gri_direction"] = gri.direction.value
        row["weakest_system"] = gri.weakest_system.value if gri.weakest_system else "none"

        return row
