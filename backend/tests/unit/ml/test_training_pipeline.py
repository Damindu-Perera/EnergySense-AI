
"""Tests for the end-to-end energy forecasting training pipeline."""

import numpy as np
import pandas as pd
import pytest

from backend.app.ml.training_pipeline import (
    EnergyForecastingPipeline,
    InsufficientTrainingDataError,
)


class FakeDataPreparator:
    """Provide controlled hourly data without connecting to InfluxDB."""

    def __init__(self, dataframe):
        self.dataframe = dataframe
        self.closed = False

    def prepare_household_dataset(self, start="-30d", window="1h"):
        return self.dataframe.copy()

    def close(self):
        self.closed = True


@pytest.fixture
def historical_data():
    timestamps = pd.date_range(
        start="2026-01-01 00:00:00",
        periods=120,
        freq="1h",
        tz="UTC",
    )

    hours = np.arange(120)

    energy = (
        2.0
        + 0.5 * np.sin(hours * 2 * np.pi / 24)
        + 0.2 * np.sin(hours * 2 * np.pi / 168)
        + hours * 0.002
    )

    return pd.DataFrame({
        "time": timestamps,
        "energy_wh": energy * 1000,
        "energy_kwh": energy,
    })


def test_pipeline_completes_successfully(historical_data, tmp_path):
    preparator = FakeDataPreparator(historical_data)

    model_path = tmp_path / "models" / "energy_model.joblib"

    pipeline = EnergyForecastingPipeline(
        preparator=preparator,
        minimum_samples=30,
        model_path=str(model_path),
    )

    result = pipeline.run()

    assert result["status"] == "success"
    assert result["feature_samples"] >= 30
    assert result["model_trained_on_all_features"] is True
    assert model_path.exists()
    assert preparator.closed is True


def test_pipeline_returns_evaluation_metrics(historical_data, tmp_path):
    preparator = FakeDataPreparator(historical_data)

    pipeline = EnergyForecastingPipeline(
        preparator=preparator,
        model_path=str(tmp_path / "model.joblib"),
    )

    result = pipeline.run()

    evaluation = result["evaluation"]

    assert "mae" in evaluation["random_forest"]
    assert "rmse" in evaluation["random_forest"]
    assert "mae" in evaluation["baseline"]
    assert "rmse" in evaluation["baseline"]
    assert "mae_percent" in evaluation["improvement"]


def test_pipeline_rejects_empty_historical_data(tmp_path):
    preparator = FakeDataPreparator(
        pd.DataFrame(columns=["time", "energy_wh", "energy_kwh"])
    )

    pipeline = EnergyForecastingPipeline(
        preparator=preparator,
        model_path=str(tmp_path / "model.joblib"),
    )

    with pytest.raises(InsufficientTrainingDataError, match="No historical"):
        pipeline.run()

    assert preparator.closed is True


def test_pipeline_rejects_insufficient_features(tmp_path):
    timestamps = pd.date_range(
        start="2026-01-01 00:00:00",
        periods=30,
        freq="1h",
        tz="UTC",
    )

    dataframe = pd.DataFrame({
        "time": timestamps,
        "energy_wh": np.arange(1, 31, dtype=float) * 100,
        "energy_kwh": np.arange(1, 31, dtype=float) / 10,
    })

    preparator = FakeDataPreparator(dataframe)

    pipeline = EnergyForecastingPipeline(
        preparator=preparator,
        minimum_samples=30,
        model_path=str(tmp_path / "model.joblib"),
    )

    with pytest.raises(InsufficientTrainingDataError, match="usable training"):
        pipeline.run()

    assert preparator.closed is True


def test_pipeline_does_not_save_model_when_data_is_insufficient(tmp_path):
    timestamps = pd.date_range(
        start="2026-01-01 00:00:00",
        periods=30,
        freq="1h",
        tz="UTC",
    )

    dataframe = pd.DataFrame({
        "time": timestamps,
        "energy_wh": np.arange(1, 31, dtype=float) * 100,
        "energy_kwh": np.arange(1, 31, dtype=float) / 10,
    })

    model_path = tmp_path / "model.joblib"

    pipeline = EnergyForecastingPipeline(
        preparator=FakeDataPreparator(dataframe),
        minimum_samples=30,
        model_path=str(model_path),
    )

    with pytest.raises(InsufficientTrainingDataError):
        pipeline.run()

    assert not model_path.exists()


def test_pipeline_closes_preparator_when_preparation_fails():
    class FailingPreparator(FakeDataPreparator):
        def prepare_household_dataset(self, start="-30d", window="1h"):
            raise RuntimeError("Simulated database error")

    preparator = FailingPreparator(pd.DataFrame())

    pipeline = EnergyForecastingPipeline(preparator=preparator)

    with pytest.raises(RuntimeError, match="Simulated database error"):
        pipeline.run()

    assert preparator.closed is True


def test_pipeline_rejects_invalid_minimum_samples():
    with pytest.raises(ValueError, match="at least 3"):
        EnergyForecastingPipeline(minimum_samples=2)


def test_pipeline_rejects_invalid_test_size():
    with pytest.raises(ValueError, match="test_size"):
        EnergyForecastingPipeline(test_size=1.0)
