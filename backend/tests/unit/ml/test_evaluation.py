
"""Tests for chronological energy forecasting evaluation."""

import numpy as np
import pandas as pd
import pytest

from backend.app.ml.evaluation import EnergyModelEvaluator
from backend.app.ml.feature_engineering import EnergyFeatureEngineer
from backend.app.ml.forecasting_model import EnergyForecastingModel


@pytest.fixture
def engineered_data():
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

    historical_data = pd.DataFrame({
        "time": timestamps,
        "energy_kwh": energy,
    })

    return EnergyFeatureEngineer.create_features(historical_data)


@pytest.fixture
def evaluator():
    return EnergyModelEvaluator()


def test_splits_data_chronologically(engineered_data, evaluator):
    train, test = evaluator.split_data(engineered_data)

    assert train["target_time"].max() < test["target_time"].min()
    assert len(train) + len(test) == len(engineered_data)


def test_uses_expected_test_size(engineered_data, evaluator):
    train, test = evaluator.split_data(
        engineered_data,
        test_size=0.2,
    )

    expected_test_count = int(np.ceil(len(engineered_data) * 0.2))

    assert len(test) == expected_test_count
    assert len(train) == len(engineered_data) - expected_test_count


def test_sorts_unsorted_data_before_splitting(engineered_data, evaluator):
    shuffled = engineered_data.sample(
        frac=1,
        random_state=42,
    )

    train, test = evaluator.split_data(shuffled)

    assert train["target_time"].is_monotonic_increasing
    assert test["target_time"].is_monotonic_increasing
    assert train["target_time"].max() < test["target_time"].min()


def test_rejects_invalid_test_size(engineered_data, evaluator):
    with pytest.raises(ValueError, match="test_size"):
        evaluator.split_data(engineered_data, test_size=1.0)


def test_rejects_insufficient_observations(evaluator):
    dataframe = pd.DataFrame({
        "target_time": pd.to_datetime(
            ["2026-01-01 00:00:00", "2026-01-01 01:00:00"],
            utc=True,
        ),
        "target_energy_kwh": [1.0, 2.0],
        "lag_1": [0.8, 1.0],
        **{
            column: [0.1, 0.2]
            for column in EnergyFeatureEngineer.FEATURE_COLUMNS
            if column != "lag_1"
        },
    })

    with pytest.raises(ValueError, match="At least two training"):
        evaluator.split_data(dataframe, test_size=0.5)


def test_rejects_duplicate_timestamps(engineered_data, evaluator):
    dataframe = pd.concat(
        [engineered_data, engineered_data.iloc[[0]]],
        ignore_index=True,
    )

    with pytest.raises(ValueError, match="duplicate"):
        evaluator.split_data(dataframe)


def test_rejects_missing_required_columns(engineered_data, evaluator):
    invalid_data = engineered_data.drop(columns=["lag_1"])

    with pytest.raises(ValueError, match="missing required columns"):
        evaluator.split_data(invalid_data)


def test_evaluates_random_forest_against_baseline(
    engineered_data,
    evaluator,
):
    model = EnergyForecastingModel(
        n_estimators=20,
        random_state=42,
    )

    result = evaluator.evaluate(
        model,
        engineered_data,
        test_size=0.2,
    )

    assert model.is_trained
    assert result["train_samples"] + result["test_samples"] == len(
        engineered_data
    )

    assert result["random_forest"]["mae"] >= 0
    assert result["random_forest"]["rmse"] >= 0
    assert result["baseline"]["mae"] >= 0
    assert result["baseline"]["rmse"] >= 0


def test_returns_actual_and_predicted_values(
    engineered_data,
    evaluator,
):
    model = EnergyForecastingModel(n_estimators=20)

    result = evaluator.evaluate(model, engineered_data)

    comparison = result["comparison"]

    assert len(comparison) == result["test_samples"]

    assert {
        "target_time",
        "actual_energy_kwh",
        "random_forest_prediction_kwh",
        "baseline_prediction_kwh",
    }.issubset(comparison.columns)


def test_returns_percentage_improvement(
    engineered_data,
    evaluator,
):
    model = EnergyForecastingModel(n_estimators=20)

    result = evaluator.evaluate(model, engineered_data)

    improvement = result["improvement"]

    assert improvement["mae_percent"] is not None
    assert improvement["rmse_percent"] is not None


def test_rejects_invalid_model(engineered_data, evaluator):
    with pytest.raises(TypeError, match="EnergyForecastingModel"):
        evaluator.evaluate(object(), engineered_data)


def test_rejects_empty_dataset(evaluator):
    with pytest.raises(ValueError, match="cannot be empty"):
        evaluator.split_data(pd.DataFrame())
