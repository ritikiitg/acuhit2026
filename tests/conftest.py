"""
Pytest shared fixtures for ICTS test suite.
"""

import pandas as pd
import pytest
import numpy as np

from icts.data.synthetic import SyntheticDataGenerator


@pytest.fixture
def seed() -> int:
    """Fixed seed for reproducibility."""
    return 42


@pytest.fixture
def synthetic_data(seed: int) -> dict[str, pd.DataFrame]:
    """Generate a small synthetic dataset for testing."""
    generator = SyntheticDataGenerator(seed=seed)
    return generator.generate(n_patients=20)


@pytest.fixture
def patients(synthetic_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    return synthetic_data["patients"]


@pytest.fixture
def labs(synthetic_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    return synthetic_data["labs"]


@pytest.fixture
def vitals(synthetic_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    return synthetic_data["vitals"]


@pytest.fixture
def notes(synthetic_data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    return synthetic_data["notes"]
