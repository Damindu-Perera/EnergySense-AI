
"""Tests for the Random Forest energy forecasting model."""

import numpy as np
import pandas as pd
import pytest

from backend.app.ml.feature_engineering import EnergyFeatureEngineer
from backend.app.ml.forecasting_model import EnergyForecastingModel


@pytest.fixture
def engineered_data():
    timestamps = pd.date_range(
        start="2026-01-01 00:00:00",
        periods=100,
        freq="1h",
        tz="UTC",
    )

    energy = (
        2.0
        + np.sin(np.arange(100) * 2 * np.pi / 24)
        + np.arange(100) * 0.005
    )

    historical_data = pd.DataFrame({
        "time": timestamps,
        "energy_kwh": energy,
    })

    return EnergyFeatureEngineer.create_features(historical_data)


@pytest.fixture
def trained_model(engineered_data):
    model = EnergyForecastingModel(
        n_estimators=20,
        random_state=42,
    )
    model.train(engineered_data)

    return model


def test_model_trains_successfully(engineered_data):
    model = EnergyForecastingModel(n_estimators=20)

    result = model.train(engineered_data)

    assert result is model
    assert model.is_trained is True


def test_model_generates_predictions(engineered_data, trained_model):
    predictions = trained_model.predict(engineered_data)

    assert len(predictions) == len(engineered_data)
    assert np.isfinite(predictions).all()
    assert (predictions >= 0).all()


def test_predictions_are_reproducible(engineered_data):
    first_model = EnergyForecastingModel(
        n_estimators=20,
        random_state=42,
    )
    second_model = EnergyForecastingModel(
        n_estimators=20,
        random_state=42,
    )

    first_model.train(engineered_data)
    second_model.train(engineered_data)

    first_predictions = first_model.predict(engineered_data)
    second_predictions = second_model.predict(engineered_data)

    np.testing.assert_allclose(
        first_predictions,
        second_predictions,
    )


def test_feature_importance_is_available(trained_model):
    importance = trained_model.get_feature_importance()

    assert set(importance) == set(EnergyFeatureEngineer.FEATURE_COLUMNS)
    assert all(value >= 0 for value in importance.values())
    assert sum(importance.values()) == pytest.approx(1.0)


def test_untrained_model_cannot_predict(engineered_data):
    model = EnergyForecastingModel()

    with pytest.raises(RuntimeError, match="not been trained"):
        model.predict(engineered_data)


def test_untrained_model_cannot_be_saved(tmp_path):
    model = EnergyForecastingModel()

    with pytest.raises(RuntimeError, match="untrained"):
        model.save(str(tmp_path / "model.joblib"))


def test_model_rejects_missing_feature(engineered_data):
    model = EnergyForecastingModel()

    invalid_data = engineered_data.drop(
        columns=["lag_1"]
    )

    with pytest.raises(ValueError, match="Missing feature columns"):
        model.train(invalid_data)


def test_model_rejects_missing_target(engineered_data):
    model = EnergyForecastingModel()

    invalid_data = engineered_data.drop(
        columns=["target_energy_kwh"]
    )

    with pytest.raises(ValueError, match="target_energy_kwh"):
        model.train(invalid_data)


def test_model_rejects_negative_targets(engineered_data):
    model = EnergyForecastingModel()

    invalid_data = engineered_data.copy()
    invalid_data.loc[
        invalid_data.index[0], "target_energy_kwh"
    ] = -1.0

    with pytest.raises(ValueError, match="cannot be negative"):
        model.train(invalid_data)


def test_model_rejects_missing_feature_values(engineered_data):
    model = EnergyForecastingModel()

    invalid_data = engineered_data.copy()
    invalid_data.loc[invalid_data.index[0], "lag_1"] = np.nan

    with pytest.raises(ValueError, match="missing or invalid"):
        model.train(invalid_data)


def test_model_rejects_insufficient_training_data(engineered_data):
    model = EnergyForecastingModel()

    with pytest.raises(ValueError, match="At least two"):
        model.train(engineered_data.iloc[:1])


def test_model_save_and_load(engineered_data, trained_model, tmp_path):
    model_path = tmp_path / "models" / "energy_model.joblib"

    saved_path = trained_model.save(str(model_path))

    assert saved_path.exists()

    loaded_model = EnergyForecastingModel.load(str(saved_path))

    original_predictions = trained_model.predict(engineered_data)
    loaded_predictions = loaded_model.predict(engineered_data)

    np.testing.assert_allclose(
        original_predictions,
        loaded_predictions,
    )


def test_model_load_rejects_missing_file(tmp_path):
    missing_path = tmp_path / "missing_model.joblib"

    with pytest.raises(FileNotFoundError):
        EnergyForecastingModel.load(str(missing_path))


def test_model_rejects_invalid_estimator_count():
    with pytest.raises(ValueError, match="at least 1"):
        EnergyForecastingModel(n_estimators=0)
