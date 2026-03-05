"""
Multi-Target Prediction Models — LightGBM models for prognosis, LOS, and resources.

Trains separate models for each prediction target, with built-in
cross-validation and metric tracking.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, KFold
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    roc_auc_score,
)
from sklearn.preprocessing import LabelEncoder

from icts.logging import get_logger

logger = get_logger(__name__)


class ICTSPredictor:
    """Multi-target prediction system using LightGBM.

    Trains separate models for:
    1. Prognosis classification (improving/stable/worsening)
    2. Length of Stay regression (days)
    """

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed
        self.prognosis_model: lgb.Booster | None = None
        self.los_model: lgb.Booster | None = None
        self.label_encoder = LabelEncoder()
        self.feature_names: list[str] = []
        self.metrics: dict[str, Any] = {}

    def train(
        self,
        features: pd.DataFrame,
        targets: pd.DataFrame,
        feature_cols: list[str] | None = None,
    ) -> dict[str, Any]:
        """Train all prediction models.

        Args:
            features: Unified feature matrix.
            targets: Target DataFrame with 'trajectory' and 'los_days' columns.
            feature_cols: Optional list of feature column names.

        Returns:
            Dictionary of training metrics.
        """
        logger.info("training_start")

        # Prepare features
        if feature_cols is None:
            exclude = {"patient_id", "los_days", "trajectory", "discharge_status"}
            feature_cols = [c for c in features.columns if c not in exclude]

        self.feature_names = feature_cols

        # Filter to numeric columns only
        X = features[feature_cols].copy()
        for col in X.columns:
            if X[col].dtype == "object" or X[col].dtype.name == "category":
                X[col] = pd.Categorical(X[col]).codes

        X = X.fillna(0).astype(float)

        # ── Train Prognosis Model ────────────────────────────────────
        if "trajectory" in targets.columns:
            y_prog = self.label_encoder.fit_transform(targets["trajectory"])
            self.prognosis_model, prog_metrics = self._train_classifier(
                X, y_prog, "prognosis"
            )
            self.metrics["prognosis"] = prog_metrics

        # ── Train LOS Model ─────────────────────────────────────────
        if "los_days" in targets.columns:
            y_los = targets["los_days"].astype(float).values
            self.los_model, los_metrics = self._train_regressor(
                X, y_los, "los"
            )
            self.metrics["los"] = los_metrics

        logger.info("training_complete", metrics=self.metrics)
        return self.metrics

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        """Generate predictions for new patients.

        Args:
            features: Feature DataFrame (same columns as training).

        Returns:
            DataFrame with prediction columns.
        """
        X = features[self.feature_names].copy()
        for col in X.columns:
            if X[col].dtype == "object" or X[col].dtype.name == "category":
                X[col] = pd.Categorical(X[col]).codes
        X = X.fillna(0).astype(float)

        results = pd.DataFrame({"patient_id": features["patient_id"]})

        # Prognosis predictions
        if self.prognosis_model is not None:
            proba = self.prognosis_model.predict(X)
            if proba.ndim == 2:
                results["prognosis_class"] = np.argmax(proba, axis=1)
                results["prognosis_label"] = self.label_encoder.inverse_transform(
                    results["prognosis_class"]
                )
                results["prognosis_confidence"] = np.max(proba, axis=1)
                for i, cls in enumerate(self.label_encoder.classes_):
                    results[f"prob_{cls}"] = proba[:, i]
            else:
                results["prognosis_prob"] = proba

        # LOS predictions
        if self.los_model is not None:
            los_pred = self.los_model.predict(X)
            results["predicted_los_days"] = np.maximum(los_pred, 0)

        return results

    def save(self, model_dir: Path) -> None:
        """Save trained models to disk."""
        model_dir.mkdir(parents=True, exist_ok=True)

        if self.prognosis_model:
            self.prognosis_model.save_model(str(model_dir / "prognosis_model.lgb"))
        if self.los_model:
            self.los_model.save_model(str(model_dir / "los_model.lgb"))

        # Save metadata
        meta = {
            "feature_names": self.feature_names,
            "label_classes": list(self.label_encoder.classes_) if hasattr(self.label_encoder, "classes_") else [],
            "metrics": self.metrics,
        }
        with open(model_dir / "model_meta.json", "w") as f:
            json.dump(meta, f, indent=2, default=str)

        logger.info("models_saved", dir=str(model_dir))

    def load(self, model_dir: Path) -> None:
        """Load trained models from disk."""
        prog_path = model_dir / "prognosis_model.lgb"
        los_path = model_dir / "los_model.lgb"

        if prog_path.exists():
            self.prognosis_model = lgb.Booster(model_file=str(prog_path))
        if los_path.exists():
            self.los_model = lgb.Booster(model_file=str(los_path))

        meta_path = model_dir / "model_meta.json"
        if meta_path.exists():
            with open(meta_path) as f:
                meta = json.load(f)
            self.feature_names = meta.get("feature_names", [])
            classes = meta.get("label_classes", [])
            if classes:
                self.label_encoder.classes_ = np.array(classes)

        logger.info("models_loaded", dir=str(model_dir))

    # ── Private training methods ─────────────────────────────────────

    def _train_classifier(
        self, X: pd.DataFrame, y: np.ndarray, name: str
    ) -> tuple[lgb.Booster, dict]:
        """Train a LightGBM classifier with cross-validation."""
        n_classes = len(np.unique(y))
        params = {
            "objective": "multiclass" if n_classes > 2 else "binary",
            "num_class": n_classes if n_classes > 2 else 1,
            "metric": "multi_logloss" if n_classes > 2 else "binary_logloss",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "max_depth": 6,
            "min_data_in_leaf": 5,
            "feature_fraction": 0.8,
            "bagging_fraction": 0.8,
            "bagging_freq": 5,
            "verbose": -1,
            "seed": self.seed,
        }

        # Cross-validation metrics
        n_splits = min(5, max(2, len(y) // 10))
        skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=self.seed)
        cv_scores = []

        for train_idx, val_idx in skf.split(X, y):
            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]

            dtrain = lgb.Dataset(X_train, label=y_train)
            dval = lgb.Dataset(X_val, label=y_val, reference=dtrain)

            model = lgb.train(
                params,
                dtrain,
                num_boost_round=200,
                valid_sets=[dval],
                callbacks=[lgb.early_stopping(20), lgb.log_evaluation(0)],
            )

            preds = model.predict(X_val)
            if preds.ndim == 2:
                pred_classes = np.argmax(preds, axis=1)
            else:
                pred_classes = (preds > 0.5).astype(int)
            cv_scores.append(accuracy_score(y_val, pred_classes))

        # Train final model on full data
        dtrain_full = lgb.Dataset(X, label=y)
        final_model = lgb.train(params, dtrain_full, num_boost_round=200)

        metrics = {
            "cv_accuracy_mean": round(float(np.mean(cv_scores)), 4),
            "cv_accuracy_std": round(float(np.std(cv_scores)), 4),
        }

        logger.info(f"{name}_trained", **metrics)
        return final_model, metrics

    def _train_regressor(
        self, X: pd.DataFrame, y: np.ndarray, name: str
    ) -> tuple[lgb.Booster, dict]:
        """Train a LightGBM regressor with cross-validation."""
        params = {
            "objective": "regression",
            "metric": "mae",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "max_depth": 6,
            "min_data_in_leaf": 5,
            "feature_fraction": 0.8,
            "bagging_fraction": 0.8,
            "bagging_freq": 5,
            "verbose": -1,
            "seed": self.seed,
        }

        n_splits = min(5, max(2, len(y) // 10))
        kf = KFold(n_splits=n_splits, shuffle=True, random_state=self.seed)
        cv_maes = []

        for train_idx, val_idx in kf.split(X):
            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]

            dtrain = lgb.Dataset(X_train, label=y_train)
            dval = lgb.Dataset(X_val, label=y_val, reference=dtrain)

            model = lgb.train(
                params,
                dtrain,
                num_boost_round=200,
                valid_sets=[dval],
                callbacks=[lgb.early_stopping(20), lgb.log_evaluation(0)],
            )

            preds = model.predict(X_val)
            cv_maes.append(mean_absolute_error(y_val, preds))

        # Train final model on full data
        dtrain_full = lgb.Dataset(X, label=y)
        final_model = lgb.train(params, dtrain_full, num_boost_round=200)

        metrics = {
            "cv_mae_mean": round(float(np.mean(cv_maes)), 4),
            "cv_mae_std": round(float(np.std(cv_maes)), 4),
        }

        logger.info(f"{name}_trained", **metrics)
        return final_model, metrics
