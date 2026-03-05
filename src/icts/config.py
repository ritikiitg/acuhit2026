"""
ICTS Configuration Management.

Centralized, type-safe configuration using pydantic-settings.
All settings are loaded from environment variables or .env file.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="ICTS_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Application ──────────────────────────────────────────────────
    env: Literal["development", "staging", "production"] = "development"
    debug: bool = True
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # ── Paths ────────────────────────────────────────────────────────
    data_dir: Path = Path("./data")
    model_dir: Path = Path("./models")
    reports_dir: Path = Path("./reports")

    # ── Reproducibility ──────────────────────────────────────────────
    random_seed: int = 42

    # ── API ───────────────────────────────────────────────────────────
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1
    cors_origins: list[str] = ["http://localhost:8501"]

    # ── Dashboard ────────────────────────────────────────────────────
    dashboard_port: int = 8501

    # ── Model ────────────────────────────────────────────────────────
    model_type: Literal["lightgbm", "xgboost"] = "lightgbm"
    shap_enabled: bool = True

    # ── NLP ───────────────────────────────────────────────────────────
    spacy_model: str = "en_core_web_sm"

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        """Parse CORS origins from JSON string or list."""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v

    @property
    def raw_data_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def processed_data_dir(self) -> Path:
        return self.data_dir / "processed"

    @property
    def synthetic_data_dir(self) -> Path:
        return self.data_dir / "synthetic"

    def ensure_directories(self) -> None:
        """Create all required directories if they don't exist."""
        for directory in [
            self.data_dir,
            self.raw_data_dir,
            self.processed_data_dir,
            self.synthetic_data_dir,
            self.model_dir,
            self.reports_dir,
            self.reports_dir / "figures",
            self.reports_dir / "ablation",
        ]:
            directory.mkdir(parents=True, exist_ok=True)


# Singleton instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get the global settings instance (lazy singleton)."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
