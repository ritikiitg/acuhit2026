"""Unit tests for ICTS pipeline modules."""

import numpy as np
import pandas as pd
import pytest

from icts.data.synthetic import SyntheticDataGenerator
from icts.data.preprocessor import Preprocessor
from icts.data.validators import DataValidator
from icts.modules.trajectory.engine import TrajectoryEngine
from icts.modules.trajectory.timeline import TimelineBuilder
from icts.modules.trajectory.features import TemporalFeatureExtractor
from icts.modules.organ_scores.cardiac import CardiacScorer
from icts.modules.organ_scores.respiratory import RespiratoryScorer
from icts.modules.organ_scores.renal import RenalScorer
from icts.modules.organ_scores.inflammatory import InflammatoryScorer
from icts.modules.organ_scores.scorer import MORSScorer
from icts.modules.organ_scores.gri import compute_gri
from icts.modules.contradiction.claim_extractor import ClaimExtractor
from icts.modules.contradiction.detector import ContradictionDetector
from icts.prediction.features import FeatureAssembler
from icts.domain.scores import OrganSystem, TrendDirection


# ═══════════════════════════════════════════════════════════════════════
# Synthetic Data Tests
# ═══════════════════════════════════════════════════════════════════════

class TestSyntheticDataGenerator:
    def test_generates_correct_number_of_patients(self):
        gen = SyntheticDataGenerator(seed=42)
        data = gen.generate(n_patients=10)
        assert len(data["patients"]) == 10

    def test_all_datasets_present(self):
        gen = SyntheticDataGenerator(seed=42)
        data = gen.generate(n_patients=5)
        assert "patients" in data
        assert "labs" in data
        assert "vitals" in data
        assert "notes" in data

    def test_reproducibility(self):
        data1 = SyntheticDataGenerator(seed=42).generate(n_patients=5)
        data2 = SyntheticDataGenerator(seed=42).generate(n_patients=5)
        pd.testing.assert_frame_equal(data1["patients"], data2["patients"])

    def test_labs_have_required_columns(self):
        gen = SyntheticDataGenerator(seed=42)
        data = gen.generate(n_patients=5)
        assert "patient_id" in data["labs"].columns
        assert "timestamp" in data["labs"].columns
        assert "test_name" in data["labs"].columns
        assert "value" in data["labs"].columns


# ═══════════════════════════════════════════════════════════════════════
# Preprocessor Tests
# ═══════════════════════════════════════════════════════════════════════

class TestPreprocessor:
    def test_preprocess_all(self, synthetic_data):
        preprocessor = Preprocessor()
        processed = preprocessor.preprocess_all(synthetic_data)
        assert "vitals" in processed
        assert "labs" in processed
        assert "notes" in processed

    def test_lab_names_standardized(self, synthetic_data):
        preprocessor = Preprocessor()
        processed = preprocessor.preprocess_all(synthetic_data)
        # All test names should be lowercase with underscores
        test_names = processed["labs"]["test_name"].unique()
        for name in test_names:
            assert name == name.lower()
            assert " " not in name


# ═══════════════════════════════════════════════════════════════════════
# Validator Tests
# ═══════════════════════════════════════════════════════════════════════

class TestDataValidator:
    def test_validate_valid_data(self, synthetic_data):
        validator = DataValidator()
        results = validator.validate_all(synthetic_data)
        assert results["patients"].is_valid

    def test_validate_empty_data(self):
        validator = DataValidator()
        result = validator.validate_patients(pd.DataFrame())
        assert not result.is_valid


# ═══════════════════════════════════════════════════════════════════════
# Trajectory Engine Tests
# ═══════════════════════════════════════════════════════════════════════

class TestTimelineBuilder:
    def test_builds_timeline(self, patients, labs, vitals, notes):
        builder = TimelineBuilder()
        timeline = builder.build(patients, labs, vitals, notes)
        assert not timeline.empty
        assert "patient_id" in timeline.columns
        assert "timestamp" in timeline.columns
        assert "event_type" in timeline.columns

    def test_timeline_sorted(self, patients, labs, vitals, notes):
        builder = TimelineBuilder()
        timeline = builder.build(patients, labs, vitals, notes)
        for _, group in timeline.groupby("patient_id"):
            timestamps = pd.to_datetime(group["timestamp"])
            assert timestamps.is_monotonic_increasing


class TestTemporalFeatureExtractor:
    def test_extracts_features(self, patients, labs, vitals, notes):
        builder = TimelineBuilder()
        timeline = builder.build(patients, labs, vitals, notes)
        extractor = TemporalFeatureExtractor()
        features = extractor.extract(timeline)
        assert not features.empty
        assert "patient_id" in features.columns
        assert "total_events" in features.columns
        assert "events_per_hour" in features.columns


class TestTrajectoryEngine:
    def test_full_pipeline(self, patients, labs, vitals, notes):
        engine = TrajectoryEngine()
        features = engine.process(patients, labs, vitals, notes)
        assert not features.empty
        assert len(features) == len(patients)


# ═══════════════════════════════════════════════════════════════════════
# Organ Score Tests
# ═══════════════════════════════════════════════════════════════════════

class TestCardiacScorer:
    def test_normal_heart_rate_scores_high(self):
        scorer = CardiacScorer()
        vitals = pd.DataFrame({
            "vital_type": ["heart_rate"] * 5,
            "value": [75, 78, 72, 80, 76],
        })
        result = scorer.compute_score(pd.DataFrame(), vitals)
        assert result["score"] > 70

    def test_tachycardia_scores_low(self):
        scorer = CardiacScorer()
        vitals = pd.DataFrame({
            "vital_type": ["heart_rate"] * 5,
            "value": [130, 135, 140, 145, 150],
        })
        result = scorer.compute_score(pd.DataFrame(), vitals)
        assert result["score"] < 50


class TestRenalScorer:
    def test_normal_creatinine_scores_high(self):
        scorer = RenalScorer()
        labs = pd.DataFrame({
            "test_name": ["creatinine"] * 5,
            "value": [0.9, 0.95, 0.88, 0.92, 0.90],
        })
        result = scorer.compute_score(labs, pd.DataFrame())
        assert result["score"] > 60

    def test_elevated_creatinine_scores_low(self):
        scorer = RenalScorer()
        labs = pd.DataFrame({
            "test_name": ["creatinine"] * 5,
            "value": [1.5, 2.0, 2.5, 3.0, 3.5],
        })
        result = scorer.compute_score(labs, pd.DataFrame())
        assert result["score"] < 50


class TestMORSScorer:
    def test_scores_all_patients(self, patients, labs, vitals):
        scorer = MORSScorer()
        results = scorer.process(patients, labs, vitals)
        assert len(results) == len(patients)
        assert "cardiac_score" in results.columns
        assert "gri_score" in results.columns


class TestGRI:
    def test_harmonic_mean_penalizes_low_scores(self):
        # If one organ is very low, GRI should be low
        organ_scores = {
            OrganSystem.CARDIAC: {"score": 90, "direction": TrendDirection.STABLE},
            OrganSystem.RESPIRATORY: {"score": 85, "direction": TrendDirection.STABLE},
            OrganSystem.RENAL: {"score": 10, "direction": TrendDirection.WORSENING},
            OrganSystem.INFLAMMATORY: {"score": 80, "direction": TrendDirection.IMPROVING},
        }
        gri = compute_gri(organ_scores, "test_patient")
        assert gri.gri_score < 40  # One failing organ drags GRI down
        assert gri.weakest_system == OrganSystem.RENAL


# ═══════════════════════════════════════════════════════════════════════
# Contradiction Detector Tests
# ═══════════════════════════════════════════════════════════════════════

class TestClaimExtractor:
    def test_detects_improving_claim(self):
        extractor = ClaimExtractor()
        notes = pd.DataFrame({
            "patient_id": ["P1"],
            "timestamp": ["2025-01-01"],
            "text": ["Patient shows signs of improvement and is recovering well."],
        })
        claims = extractor.extract_claims(notes)
        assert len(claims) > 0
        assert claims[0].assessment == TrendDirection.IMPROVING

    def test_detects_worsening_claim(self):
        extractor = ClaimExtractor()
        notes = pd.DataFrame({
            "patient_id": ["P1"],
            "timestamp": ["2025-01-01"],
            "text": ["Patient condition deteriorating. Hemodynamic instability developing."],
        })
        claims = extractor.extract_claims(notes)
        assert len(claims) > 0
        assert claims[0].assessment == TrendDirection.WORSENING

    def test_detects_stable_claim(self):
        extractor = ClaimExtractor()
        notes = pd.DataFrame({
            "patient_id": ["P1"],
            "timestamp": ["2025-01-01"],
            "text": ["Patient remains clinically stable. No acute changes."],
        })
        claims = extractor.extract_claims(notes)
        assert len(claims) > 0
        assert claims[0].assessment == TrendDirection.STABLE

    def test_detects_hedging(self):
        extractor = ClaimExtractor()
        notes = pd.DataFrame({
            "patient_id": ["P1"],
            "timestamp": ["2025-01-01"],
            "text": ["Patient likely improving but appears uncertain at this time."],
        })
        claims = extractor.extract_claims(notes)
        assert len(claims) > 0
        assert claims[0].is_hedged
        assert claims[0].confidence < 1.0


class TestContradictionDetector:
    def test_full_pipeline(self, patients, notes, labs, vitals):
        # First run MORS to get scores
        scorer = MORSScorer()
        mors_scores = scorer.process(patients, labs, vitals)

        detector = ContradictionDetector()
        features = detector.process(patients, notes, labs, vitals, mors_scores)
        assert not features.empty
        assert "n_contradictions" in features.columns


# ═══════════════════════════════════════════════════════════════════════
# Feature Assembly Tests
# ═══════════════════════════════════════════════════════════════════════

class TestFeatureAssembler:
    def test_assembles_all_modules(self, patients, labs, vitals, notes):
        # Run all modules
        trajectory_engine = TrajectoryEngine()
        traj_features = trajectory_engine.process(patients, labs, vitals, notes)

        mors_scorer = MORSScorer()
        mors_features = mors_scorer.process(patients, labs, vitals)

        ccd = ContradictionDetector()
        ccd_features = ccd.process(patients, notes, labs, vitals, mors_features)

        # Assemble
        assembler = FeatureAssembler()
        features = assembler.assemble(patients, traj_features, mors_features, ccd_features)

        assert len(features) == len(patients)
        assert len(features.columns) > 20  # Should have many features
