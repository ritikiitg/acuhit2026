"""
Synthetic Data Generator — Create realistic clinical data for development and testing.

Generates correlated patient timelines with labs, vitals, and clinical notes
that mimic real ICU patterns. Each patient follows a trajectory archetype
(improving, stable, worsening, fluctuating) to ensure the data is meaningful
for model development.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from icts.logging import get_logger

logger = get_logger(__name__)

# ── Clinical note templates by trajectory ────────────────────────────────────

NOTE_TEMPLATES: dict[str, list[str]] = {
    "improving": [
        "Patient shows signs of improvement. Vitals trending towards normal. "
        "Continue current treatment plan.",
        "Clinical status improving. Reduced oxygen requirements. "
        "Plan to step down monitoring level.",
        "Patient responding well to treatment. Lab values normalizing. "
        "Consider discharge planning.",
        "Hemodynamically stable with improving trend. Appetite returning. "
        "Encourage mobilization.",
        "Significant improvement noted. Inflammatory markers decreasing. "
        "May transfer to general ward.",
    ],
    "stable": [
        "Patient remains clinically stable. No acute changes. "
        "Continue current management.",
        "Stable condition. Vitals within acceptable range. "
        "Awaiting lab results for further assessment.",
        "No significant changes from previous assessment. "
        "Patient comfortable, no complaints.",
        "Clinical status unchanged. Monitoring continued. "
        "Follow-up labs ordered for tomorrow.",
        "Patient stable. Current treatment well tolerated. "
        "Maintain current interventions.",
    ],
    "worsening": [
        "Patient showing signs of clinical deterioration. Increased oxygen needs. "
        "Escalating monitoring frequency.",
        "Worsening trend noted in lab values. Consider ICU transfer. "
        "Contacted specialist for consultation.",
        "Clinical status declining. New onset fever with rising inflammatory markers. "
        "Blood cultures drawn, empiric antibiotics started.",
        "Hemodynamic instability developing. Increasing vasopressor requirements. "
        "Close monitoring required.",
        "Deteriorating renal function. Creatinine rising despite fluid resuscitation. "
        "Nephrology consult requested.",
    ],
    # Contradiction-prone notes (say improving/stable but patient is actually worsening)
    "contradicting": [
        "Patient appears stable and comfortable. No acute concerns at this time. "
        "Continue current plan.",
        "Clinical assessment: improving. Patient reports feeling better. "
        "Plan to continue current management.",
        "Patient doing well overall. Tolerating diet. "
        "No changes to current treatment needed.",
        "Stable hemodynamics. Patient in good spirits. "
        "Anticipate continued recovery.",
        "Overall improving trajectory. Minor fluctuations in labs are expected. "
        "No intervention needed.",
    ],
}


class SyntheticDataGenerator:
    """Generate realistic synthetic clinical data for ICTS development.

    Creates patient cohorts with:
    - Correlated lab and vital trajectories
    - Realistic clinical notes matching patient state
    - Intentional contradictions for CCD testing
    - Varying lengths of stay and outcomes
    """

    # Trajectory types and their distribution
    TRAJECTORY_DISTRIBUTION = {
        "improving": 0.35,
        "stable": 0.25,
        "worsening": 0.25,
        "fluctuating": 0.15,
    }

    def __init__(self, seed: int = 42) -> None:
        self.rng = np.random.default_rng(seed)

    def generate(
        self,
        n_patients: int = 100,
        output_dir: Path | None = None,
    ) -> dict[str, pd.DataFrame]:
        """Generate a full synthetic dataset.

        Args:
            n_patients: Number of patients to generate.
            output_dir: If provided, save CSVs to this directory.

        Returns:
            Dictionary with keys: patients, labs, vitals, notes.
        """
        logger.info("generating_synthetic_data", n_patients=n_patients)

        patients_data = []
        labs_data = []
        vitals_data = []
        notes_data = []

        for i in range(n_patients):
            patient_id = f"P{i + 1:04d}"
            trajectory = self._pick_trajectory()
            los_days = self._generate_los(trajectory)
            admit_time = datetime(2025, 1, 1) + timedelta(
                days=int(self.rng.uniform(0, 60))
            )

            # Generate patient record
            patient = self._generate_patient(patient_id, trajectory, admit_time, los_days)
            patients_data.append(patient)

            # Generate time-series data along the trajectory
            labs_data.extend(
                self._generate_labs(patient_id, admit_time, los_days, trajectory)
            )
            vitals_data.extend(
                self._generate_vitals(patient_id, admit_time, los_days, trajectory)
            )
            notes_data.extend(
                self._generate_notes(patient_id, admit_time, los_days, trajectory)
            )

        datasets = {
            "patients": pd.DataFrame(patients_data),
            "labs": pd.DataFrame(labs_data),
            "vitals": pd.DataFrame(vitals_data),
            "notes": pd.DataFrame(notes_data),
        }

        logger.info(
            "synthetic_data_generated",
            patients=len(datasets["patients"]),
            lab_records=len(datasets["labs"]),
            vital_records=len(datasets["vitals"]),
            note_records=len(datasets["notes"]),
        )

        if output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)
            for name, df in datasets.items():
                path = output_dir / f"{name}.csv"
                df.to_csv(path, index=False)
                logger.info("saved_synthetic", file=str(path))

        return datasets

    # ── Patient generation ───────────────────────────────────────────

    def _pick_trajectory(self) -> str:
        types = list(self.TRAJECTORY_DISTRIBUTION.keys())
        probs = list(self.TRAJECTORY_DISTRIBUTION.values())
        return self.rng.choice(types, p=probs)

    def _generate_los(self, trajectory: str) -> int:
        """Generate realistic LOS based on trajectory type."""
        los_params = {
            "improving": (3, 7),
            "stable": (5, 12),
            "worsening": (7, 21),
            "fluctuating": (5, 15),
        }
        lo, hi = los_params[trajectory]
        return int(self.rng.uniform(lo, hi))

    def _generate_patient(
        self, patient_id: str, trajectory: str, admit_time: datetime, los_days: int
    ) -> dict:
        discharge_status = "alive" if trajectory != "worsening" else (
            self.rng.choice(["alive", "deceased"], p=[0.7, 0.3])
        )
        return {
            "patient_id": patient_id,
            "age": int(min(95, max(18, self.rng.normal(62, 15)))),
            "gender": self.rng.choice(["male", "female"]),
            "admission_type": self.rng.choice(
                ["emergency", "elective", "urgent"], p=[0.6, 0.2, 0.2]
            ),
            "admission_time": admit_time.isoformat(),
            "discharge_time": (admit_time + timedelta(days=los_days)).isoformat(),
            "discharge_status": discharge_status,
            "los_days": los_days,
            "trajectory": trajectory,  # Ground truth label
        }

    # ── Lab generation ───────────────────────────────────────────────

    def _generate_labs(
        self, patient_id: str, admit_time: datetime, los_days: int, trajectory: str
    ) -> list[dict]:
        """Generate lab results following the trajectory pattern."""
        records = []
        n_timepoints = max(los_days * 2, 4)  # ~2 draws per day
        hours = np.linspace(0, los_days * 24, n_timepoints)

        # Base values and trajectory slopes
        lab_configs = {
            "creatinine": {"base": 1.0, "unit": "mg/dL", "ref_lo": 0.6, "ref_hi": 1.2},
            "bun": {"base": 15, "unit": "mg/dL", "ref_lo": 7, "ref_hi": 20},
            "wbc": {"base": 9, "unit": "K/uL", "ref_lo": 4.5, "ref_hi": 11},
            "crp": {"base": 20, "unit": "mg/L", "ref_lo": 0, "ref_hi": 10},
            "hemoglobin": {"base": 13, "unit": "g/dL", "ref_lo": 12, "ref_hi": 17.5},
            "potassium": {"base": 4.0, "unit": "mEq/L", "ref_lo": 3.5, "ref_hi": 5.0},
            "sodium": {"base": 140, "unit": "mEq/L", "ref_lo": 136, "ref_hi": 145},
            "lactate": {"base": 1.5, "unit": "mmol/L", "ref_lo": 0.5, "ref_hi": 2.0},
            "platelets": {"base": 250, "unit": "K/uL", "ref_lo": 150, "ref_hi": 400},
            "glucose": {"base": 110, "unit": "mg/dL", "ref_lo": 70, "ref_hi": 140},
        }

        for test_name, config in lab_configs.items():
            # Not every patient gets every test at every timepoint
            if self.rng.random() < 0.15:  # 15% chance to skip a test entirely
                continue

            for t in hours:
                # Random chance to skip individual measurements
                if self.rng.random() < 0.2:
                    continue

                progress = t / (los_days * 24)  # 0→1 over stay
                value = self._trajectory_value(
                    config["base"], progress, trajectory, test_name
                )
                value += self.rng.normal(0, config["base"] * 0.05)  # Noise
                value = max(0.01, value)

                records.append({
                    "patient_id": patient_id,
                    "timestamp": (admit_time + timedelta(hours=float(t))).isoformat(),
                    "test_name": test_name,
                    "value": round(value, 2),
                    "unit": config["unit"],
                    "reference_low": config["ref_lo"],
                    "reference_high": config["ref_hi"],
                })

        return records

    # ── Vital signs generation ───────────────────────────────────────

    def _generate_vitals(
        self, patient_id: str, admit_time: datetime, los_days: int, trajectory: str
    ) -> list[dict]:
        """Generate vital signs following the trajectory pattern."""
        records = []
        n_timepoints = los_days * 6  # ~every 4 hours
        hours = np.linspace(0, los_days * 24, max(n_timepoints, 8))

        vital_configs = {
            "heart_rate": {"base": 80, "noise": 8},
            "systolic_bp": {"base": 120, "noise": 10},
            "diastolic_bp": {"base": 75, "noise": 7},
            "respiratory_rate": {"base": 16, "noise": 2},
            "spo2": {"base": 97, "noise": 1.5},
            "temperature": {"base": 37.0, "noise": 0.3},
        }

        for vital_type, config in vital_configs.items():
            for t in hours:
                if self.rng.random() < 0.05:  # Small chance of missing
                    continue

                progress = t / (los_days * 24)
                value = self._trajectory_value(
                    config["base"], progress, trajectory, vital_type
                )
                value += self.rng.normal(0, config["noise"])

                # Clamp to physiological ranges
                if vital_type == "spo2":
                    value = min(100, max(70, value))
                elif vital_type == "temperature":
                    value = max(35, min(42, value))

                records.append({
                    "patient_id": patient_id,
                    "timestamp": (admit_time + timedelta(hours=float(t))).isoformat(),
                    "vital_type": vital_type,
                    "value": round(value, 1),
                })

        return records

    # ── Clinical notes generation ────────────────────────────────────

    def _generate_notes(
        self, patient_id: str, admit_time: datetime, los_days: int, trajectory: str
    ) -> list[dict]:
        """Generate clinical notes, including intentional contradictions."""
        records = []
        n_notes = max(los_days, 3)  # At least 1 note per day
        note_types = ["physician", "nursing", "physician", "consultation"]

        for i in range(n_notes):
            day = i * los_days / n_notes
            timestamp = admit_time + timedelta(days=day, hours=self.rng.uniform(8, 18))

            # 20% chance of contradicting note for worsening patients
            if trajectory == "worsening" and self.rng.random() < 0.20:
                text = self.rng.choice(NOTE_TEMPLATES["contradicting"])
            else:
                text = self.rng.choice(NOTE_TEMPLATES.get(trajectory, NOTE_TEMPLATES["stable"]))

            records.append({
                "patient_id": patient_id,
                "timestamp": timestamp.isoformat(),
                "note_type": self.rng.choice(note_types),
                "text": text,
            })

        # Add discharge/epikriz note
        discharge_time = admit_time + timedelta(days=los_days, hours=-2)
        outcome = "improved and stable" if trajectory in ("improving", "stable") else (
            "remains critical" if trajectory == "worsening" else "variable course"
        )
        records.append({
            "patient_id": patient_id,
            "timestamp": discharge_time.isoformat(),
            "note_type": "discharge",
            "text": (
                f"Discharge summary: Patient admitted for {los_days} days. "
                f"Clinical course: {outcome}. "
                f"Follow-up recommended in 1-2 weeks."
            ),
        })

        return records

    # ── Trajectory value calculation ─────────────────────────────────

    def _trajectory_value(
        self, base: float, progress: float, trajectory: str, metric: str
    ) -> float:
        """Calculate a value based on trajectory type and progress.

        For 'worsening' metrics (creatinine, crp, lactate, heart_rate, etc.),
        worsening means the value INCREASES.
        For 'protective' metrics (spo2, hemoglobin, platelets),
        worsening means the value DECREASES.
        """
        # Metrics where higher = worse
        worse_up = {"creatinine", "bun", "wbc", "crp", "lactate", "glucose",
                     "heart_rate", "respiratory_rate", "temperature"}

        direction = 1.0 if metric in worse_up else -1.0

        if trajectory == "improving":
            # Start abnormal, trend toward normal
            shift = -direction * base * 0.2 * progress
        elif trajectory == "worsening":
            # Start ok, trend toward abnormal
            shift = direction * base * 0.3 * progress
        elif trajectory == "fluctuating":
            # Oscillating pattern
            shift = direction * base * 0.15 * np.sin(progress * 4 * np.pi)
        else:  # stable
            shift = 0

        return base + shift
