#!/usr/bin/env python3
"""
ICTS Pipeline Runner — Single-command entry point for the entire system.

Usage:
    python run_pipeline.py --synthetic          # Generate data + train + predict
    python run_pipeline.py --data-dir ./data    # Use existing data
    python run_pipeline.py --ablation           # Include ablation study
    python run_pipeline.py --help               # Show all options
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ICTS — Intelligent Clinical Trajectory System Pipeline"
    )
    parser.add_argument(
        "--synthetic", action="store_true",
        help="Generate synthetic data instead of loading from disk",
    )
    parser.add_argument(
        "--n-patients", type=int, default=100,
        help="Number of synthetic patients to generate (default: 100)",
    )
    parser.add_argument(
        "--data-dir", type=str, default="./data",
        help="Directory containing input data files",
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    parser.add_argument(
        "--ablation", action="store_true",
        help="Run ablation study after training",
    )
    parser.add_argument(
        "--skip-training", action="store_true",
        help="Skip model training (use pre-trained models)",
    )
    args = parser.parse_args()

    # Set seeds for reproducibility
    np.random.seed(args.seed)

    # ── Setup ────────────────────────────────────────────────────────
    from icts.config import get_settings
    from icts.logging import setup_logging

    setup_logging()
    settings = get_settings()
    settings.ensure_directories()

    from icts.logging import get_logger
    logger = get_logger("pipeline")

    logger.info("=" * 60)
    logger.info("ICTS Pipeline Starting")
    logger.info("=" * 60)
    start_time = time.time()

    # ── Step 1: Load Data ────────────────────────────────────────────
    logger.info("STEP 1: Data Loading")

    if args.synthetic:
        from icts.data.synthetic import SyntheticDataGenerator
        generator = SyntheticDataGenerator(seed=args.seed)
        datasets = generator.generate(
            n_patients=args.n_patients,
            output_dir=settings.synthetic_data_dir,
        )
        logger.info(f"Generated {args.n_patients} synthetic patients")
    else:
        from icts.data.loader import DataLoader
        loader = DataLoader(Path(args.data_dir) / "raw")
        datasets = loader.load_all()

    # ── Step 2: Validate Data ────────────────────────────────────────
    logger.info("STEP 2: Data Validation")
    from icts.data.validators import DataValidator
    validator = DataValidator()
    validation_results = validator.validate_all(datasets)

    for name, result in validation_results.items():
        logger.info(f"  {name}: {'✓ VALID' if result.is_valid else '✗ INVALID'}")
        for warning in result.warnings:
            logger.warning(f"    ⚠ {warning}")

    # ── Step 3: Preprocess ───────────────────────────────────────────
    logger.info("STEP 3: Preprocessing")
    from icts.data.preprocessor import Preprocessor
    preprocessor = Preprocessor()
    processed = preprocessor.preprocess_all(datasets)

    # ── Step 4: Module A — Trajectory Engine ─────────────────────────
    logger.info("STEP 4: Module A — Trajectory Engine")
    from icts.modules.trajectory.engine import TrajectoryEngine
    trajectory_engine = TrajectoryEngine()
    trajectory_features = trajectory_engine.process(
        processed["patients"],
        processed["labs"],
        processed["vitals"],
        processed["notes"],
    )
    logger.info(f"  Extracted {len(trajectory_features.columns) - 1} trajectory features")

    # ── Step 5: Module B — MORS ──────────────────────────────────────
    logger.info("STEP 5: Module B — Multi-Organ Reserve Scoring")
    from icts.modules.organ_scores.scorer import MORSScorer
    mors_scorer = MORSScorer()
    mors_features = mors_scorer.process(
        processed["patients"],
        processed["labs"],
        processed["vitals"],
    )
    logger.info(f"  Computed {len(mors_features.columns) - 1} MORS features")

    # ── Step 6: Module C — Contradiction Detector ────────────────────
    logger.info("STEP 6: Module C — Contradiction Detector")
    from icts.modules.contradiction.detector import ContradictionDetector
    ccd = ContradictionDetector()
    contradiction_features = ccd.process(
        processed["patients"],
        processed["notes"],
        processed["labs"],
        processed["vitals"],
        mors_features,
    )
    n_alerts = len(ccd.alerts)
    logger.info(f"  Detected {n_alerts} contradictions")
    logger.info(f"  Extracted {len(contradiction_features.columns) - 1} CCD features")

    # ── Step 7: Feature Assembly ─────────────────────────────────────
    logger.info("STEP 7: Feature Assembly")
    from icts.prediction.features import FeatureAssembler
    assembler = FeatureAssembler()
    features = assembler.assemble(
        processed["patients"],
        trajectory_features,
        mors_features,
        contradiction_features,
    )
    feature_names = assembler.get_feature_names(features)
    logger.info(f"  Total features: {len(feature_names)}")

    # ── Step 8: Model Training ───────────────────────────────────────
    if not args.skip_training:
        logger.info("STEP 8: Model Training")
        from icts.prediction.models import ICTSPredictor
        predictor = ICTSPredictor(seed=args.seed)

        targets = processed["patients"][["patient_id", "trajectory", "los_days"]].copy() if "trajectory" in processed["patients"].columns else processed["patients"][["patient_id"]].copy()

        metrics = predictor.train(features, targets, feature_cols=feature_names)

        logger.info("  Training Results:")
        for target, target_metrics in metrics.items():
            for metric_name, metric_value in target_metrics.items():
                logger.info(f"    {target}.{metric_name}: {metric_value}")

        # Save models
        predictor.save(settings.model_dir)
        logger.info(f"  Models saved to {settings.model_dir}")

        # ── Step 9: Generate Predictions ─────────────────────────────
        logger.info("STEP 9: Predictions")
        predictions = predictor.predict(features)
        predictions.to_csv(settings.reports_dir / "predictions.csv", index=False)
        logger.info(f"  Predictions saved to {settings.reports_dir / 'predictions.csv'}")

        # ── Step 10: Ablation (optional) ─────────────────────────────
        if args.ablation:
            logger.info("STEP 10: Ablation Study")
            from icts.prediction.ablation import AblationRunner
            ablation = AblationRunner(seed=args.seed)
            ablation_results = ablation.run(
                features, targets,
                output_dir=settings.reports_dir / "ablation",
            )
            logger.info("  Ablation Results:")
            print(ablation_results.to_string(index=False))

    # ── Summary ──────────────────────────────────────────────────────
    elapsed = time.time() - start_time
    logger.info("=" * 60)
    logger.info("ICTS Pipeline Complete!")
    logger.info(f"  Time: {elapsed:.1f}s")
    logger.info(f"  Patients: {len(processed['patients'])}")
    logger.info(f"  Features: {len(feature_names)}")
    logger.info(f"  Contradictions detected: {n_alerts}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
