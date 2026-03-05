"""
Ablation Study Runner — Systematically evaluate each module's contribution.

Trains models with progressively added feature groups to demonstrate
the value of each ICTS module (baseline → +trajectory → +MORS → +CCD → full).
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from icts.logging import get_logger
from icts.prediction.models import ICTSPredictor

logger = get_logger(__name__)


class AblationRunner:
    """Run ablation studies to show incremental value of each module.

    This is a key differentiator for the competition — showing that
    each module contributes meaningfully to the final predictions.
    """

    # Feature groups for ablation
    ABLATION_STAGES = {
        "baseline": {
            "description": "Static features only (age, gender, admission type)",
            "include_patterns": ["age", "is_male", "is_emergency", "is_elective"],
        },
        "+trajectory": {
            "description": "Baseline + Module A (trajectory features)",
            "include_patterns": [
                "age", "is_male", "is_emergency", "is_elective",
                "total_events", "events_per_hour", "total_hours",
                "n_lab_events", "n_vital_events", "n_note_events",
                "lab_density", "vital_density", "note_density",
                "mean_inter_event", "std_inter_event", "median_inter_event",
                "velocity_ratio", "first_half_density", "second_half_density",
                "is_accelerating", "mean_note_to_lab", "n_rapid_note_lab",
                "unique_lab", "unique_vital", "lab_diversity",
            ],
        },
        "+mors": {
            "description": "Baseline + Trajectory + Module B (organ scores)",
            "include_patterns": [
                "age", "is_male", "is_emergency", "is_elective",
                "total_events", "events_per_hour", "total_hours",
                "n_lab_events", "n_vital_events", "n_note_events",
                "lab_density", "vital_density", "note_density",
                "mean_inter_event", "std_inter_event", "median_inter_event",
                "velocity_ratio", "first_half_density", "second_half_density",
                "is_accelerating", "mean_note_to_lab", "n_rapid_note_lab",
                "unique_lab", "unique_vital", "lab_diversity",
                "cardiac", "respiratory", "renal", "inflammatory",
                "gri", "weakest",
            ],
        },
        "full_icts": {
            "description": "All modules (Baseline + Trajectory + MORS + CCD)",
            "include_patterns": None,  # Use all features
        },
    }

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed
        self.results: list[dict] = []

    def run(
        self,
        features: pd.DataFrame,
        targets: pd.DataFrame,
        output_dir: Path | None = None,
    ) -> pd.DataFrame:
        """Run the full ablation study.

        Args:
            features: Complete feature matrix from FeatureAssembler.
            targets: Target variables (trajectory, los_days).
            output_dir: Optional directory to save results.

        Returns:
            DataFrame with metrics per ablation stage.
        """
        logger.info("ablation_study_start")
        self.results = []
        all_feature_cols = [
            c for c in features.columns
            if c not in {"patient_id", "los_days", "trajectory", "discharge_status"}
        ]

        for stage_name, config in self.ABLATION_STAGES.items():
            logger.info("ablation_stage", stage=stage_name)

            # Select features for this stage
            if config["include_patterns"] is None:
                stage_features = all_feature_cols
            else:
                stage_features = [
                    col for col in all_feature_cols
                    if any(pat in col.lower() for pat in config["include_patterns"])
                ]

            if not stage_features:
                logger.warning("no_features_for_stage", stage=stage_name)
                continue

            # Train and evaluate
            predictor = ICTSPredictor(seed=self.seed)
            metrics = predictor.train(features, targets, feature_cols=stage_features)

            result = {
                "stage": stage_name,
                "description": config["description"],
                "n_features": len(stage_features),
                **{f"prognosis_{k}": v for k, v in metrics.get("prognosis", {}).items()},
                **{f"los_{k}": v for k, v in metrics.get("los", {}).items()},
            }
            self.results.append(result)

        results_df = pd.DataFrame(self.results)

        if output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)
            results_df.to_csv(output_dir / "ablation_results.csv", index=False)
            with open(output_dir / "ablation_results.json", "w") as f:
                json.dump(self.results, f, indent=2)
            logger.info("ablation_results_saved", dir=str(output_dir))

        logger.info("ablation_study_complete", stages=len(self.results))
        return results_df
