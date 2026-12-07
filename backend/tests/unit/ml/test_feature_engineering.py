
"""Tests for hourly energy feature engineering."""

import numpy as np
import pandas as pd
import pytest

from backend.app.ml.feature_engineering import EnergyFeatureEngineer


@pytest.fixture
def hourly_data():
    timestamps = pd.date_range(
        start="2026-01-05 00:00:00",
        periods=60,
        freq="1h",
        tz="UTC",
    )

    return pd.DataFrame({
        "time": timestamps,
        "energy_kwh": np.arange(1, 61, dtype=float),
    })


def test_creates_expected_feature_columns(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    assert list(result.columns) == EnergyFeatureEngineer.OUTPUT_COLUMNS


def test_creates_features_for_one_hour_ahead(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["target_time"] == pd.Timestamp(
        "2026-01-06 00:00:00", tz="UTC"
    )
    assert first["lag_1"] == 24.0
    assert first["target_energy_kwh"] == 25.0


def test_calculates_lag_features_correctly(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["lag_1"] == 24.0
    assert first["lag_2"] == 23.0
    assert first["lag_24"] == 1.0


def test_calculates_rolling_averages(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["rolling_mean_3"] == 23.0
    assert first["rolling_mean_24"] == 12.5


def test_creates_cyclical_time_features(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["hour_sin"] == pytest.approx(0.0, abs=1e-10)
    assert first["hour_cos"] == pytest.approx(1.0, abs=1e-10)


def test_identifies_weekends():
    timestamps = pd.date_range(
        start="2026-01-09 00:00:00",
        periods=48,
        freq="1h",
        tz="UTC",
    )

    dataframe = pd.DataFrame({
        "time": timestamps,
        "energy_kwh": np.arange(1, 49, dtype=float),
    })

    result = EnergyFeatureEngineer.create_features(dataframe)

    saturday_rows = result[
        result["target_time"].dt.day_of_week == 5
    ]

    assert not saturday_rows.empty
    assert (saturday_rows["is_weekend"] == 1).all()


def test_missing_hours_are_not_filled_with_zero(hourly_data):
    dataframe = hourly_data.drop(index=30)

    result = EnergyFeatureEngineer.create_features(dataframe)

    assert result["target_energy_kwh"].notna().all()
    assert not (result["target_energy_kwh"] == 0).any()

    # Missing data must invalidate feature windows that depend on it.
    assert not (
        result["target_time"]
        == pd.Timestamp("2026-01-06 07:00:00", tz="UTC")
    ).any()


def test_empty_dataframe_returns_empty_result():
    result = EnergyFeatureEngineer.create_features(
        pd.DataFrame(columns=["time", "energy_kwh"])
    )

    assert result.empty
    assert list(result.columns) == EnergyFeatureEngineer.OUTPUT_COLUMNS


def test_missing_required_column_raises_error():
    dataframe = pd.DataFrame({
        "time": ["2026-01-01 00:00:00"]
    })

    with pytest.raises(ValueError, match="missing required columns"):
        EnergyFeatureEngineer.create_features(dataframe)


def test_unsorted_input_is_handled(hourly_data):
    dataframe = hourly_data.sample(frac=1, random_state=42)

    result = EnergyFeatureEngineer.create_features(dataframe)

    assert result["target_time"].is_monotonic_increasing
