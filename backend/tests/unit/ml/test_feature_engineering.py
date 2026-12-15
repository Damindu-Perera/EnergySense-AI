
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


# ---------------------------------------------------------
# Historical feature engineering tests
# ---------------------------------------------------------

def test_creates_expected_feature_columns(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    assert list(result.columns) == EnergyFeatureEngineer.OUTPUT_COLUMNS


def test_creates_features_for_one_hour_ahead(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["target_time"] == pd.Timestamp(
        "2026-01-05 03:00:00",
        tz="UTC",
    )

    assert first["lag_1"] == 3.0
    assert first["target_energy_kwh"] == 4.0


def test_calculates_lag_features_correctly(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["lag_1"] == 3.0
    assert first["lag_2"] == 2.0


def test_calculates_three_hour_rolling_average(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["rolling_mean_3"] == 2.0


def test_creates_cyclical_time_features(hourly_data):
    result = EnergyFeatureEngineer.create_features(hourly_data)

    first = result.iloc[0]

    assert first["hour_sin"] == pytest.approx(
        np.sin(2 * np.pi * 3 / 24)
    )

    assert first["hour_cos"] == pytest.approx(
        np.cos(2 * np.pi * 3 / 24)
    )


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

    assert (
        saturday_rows["is_weekend"] == 1
    ).all()


def test_missing_hours_are_not_filled_with_zero(hourly_data):
    dataframe = hourly_data.drop(index=30)

    result = EnergyFeatureEngineer.create_features(dataframe)

    assert result["target_energy_kwh"].notna().all()

    assert not (
        result["target_energy_kwh"] == 0
    ).any()

    assert not (
        result["target_time"]
        == pd.Timestamp(
            "2026-01-06 07:00:00",
            tz="UTC",
        )
    ).any()


def test_empty_dataframe_returns_empty_result():
    result = EnergyFeatureEngineer.create_features(
        pd.DataFrame(
            columns=["time", "energy_kwh"]
        )
    )

    assert result.empty

    assert list(result.columns) == EnergyFeatureEngineer.OUTPUT_COLUMNS


def test_missing_required_column_raises_error():
    dataframe = pd.DataFrame({
        "time": ["2026-01-01 00:00:00"]
    })

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        EnergyFeatureEngineer.create_features(dataframe)


def test_unsorted_input_is_handled(hourly_data):
    dataframe = hourly_data.sample(
        frac=1,
        random_state=42,
    )

    result = EnergyFeatureEngineer.create_features(dataframe)

    assert result["target_time"].is_monotonic_increasing


# ---------------------------------------------------------
# Live prediction feature tests
# ---------------------------------------------------------

def test_creates_features_for_live_prediction(hourly_data):
    result = EnergyFeatureEngineer.create_prediction_features(
        hourly_data
    )

    assert len(result) == 1

    assert "target_time" in result.columns

    assert "target_energy_kwh" not in result.columns

    assert result.iloc[0]["target_time"] == pd.Timestamp(
        "2026-01-07 12:00:00",
        tz="UTC",
    )


def test_live_prediction_uses_latest_readings(hourly_data):
    result = EnergyFeatureEngineer.create_prediction_features(
        hourly_data
    )

    prediction = result.iloc[0]

    assert prediction["lag_1"] == 60.0
    assert prediction["lag_2"] == 59.0

    assert prediction["rolling_mean_3"] == pytest.approx(
        59.0
    )


def test_live_prediction_rejects_insufficient_history():
    dataframe = pd.DataFrame({
        "time": pd.to_datetime(
            [
                "2026-01-01 00:00:00",
                "2026-01-01 02:00:00",
            ],
            utc=True,
        ),
        "energy_kwh": [1.0, 2.0],
    })

    with pytest.raises(
        ValueError,
        match="Three consecutive",
    ):
        EnergyFeatureEngineer.create_prediction_features(
            dataframe
        )


def test_live_prediction_rejects_empty_data():
    dataframe = pd.DataFrame(
        columns=["time", "energy_kwh"]
    )

    with pytest.raises(
        ValueError,
        match="cannot be empty",
    ):
        EnergyFeatureEngineer.create_prediction_features(
            dataframe
        )


def test_live_prediction_rejects_missing_required_column():
    dataframe = pd.DataFrame({
        "time": ["2026-01-01 00:00:00"],
    })

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        EnergyFeatureEngineer.create_prediction_features(
            dataframe
        )


def test_live_prediction_rejects_invalid_energy_values():
    dataframe = pd.DataFrame({
        "time": pd.date_range(
            start="2026-01-01 00:00:00",
            periods=3,
            freq="1h",
            tz="UTC",
        ),
        "energy_kwh": [1.0, np.inf, 2.0],
    })

    with pytest.raises(
        ValueError,
        match="Three consecutive",
    ):
        EnergyFeatureEngineer.create_prediction_features(
            dataframe
        )


# ---------------------------------------------------------
# Recursive multi-horizon forecasting tests
# ---------------------------------------------------------

def test_recursive_forecast_generates_24_hour_predictions(hourly_data):
    def predictor(features):
        return float(features.iloc[0]["lag_1"]) + 0.1

    result = EnergyFeatureEngineer.generate_recursive_forecast(
        hourly_data,
        predictor,
        horizon=24,
    )

    assert len(result) == 24

    assert result["predicted_energy_kwh"].notna().all()

    assert (
        result["predicted_energy_kwh"] >= 0
    ).all()


def test_recursive_forecast_has_consecutive_timestamps(hourly_data):
    result = EnergyFeatureEngineer.generate_recursive_forecast(
        hourly_data,
        lambda features: 2.0,
        horizon=24,
    )

    differences = result["target_time"].diff().dropna()

    assert (
        differences == pd.Timedelta(hours=1)
    ).all()


def test_recursive_forecast_uses_previous_prediction(hourly_data):
    received_lags = []

    def predictor(features):
        received_lags.append(
            float(features.iloc[0]["lag_1"])
        )

        return 5.0

    EnergyFeatureEngineer.generate_recursive_forecast(
        hourly_data,
        predictor,
        horizon=3,
    )

    assert received_lags[0] == 60.0
    assert received_lags[1] == 5.0
    assert received_lags[2] == 5.0


def test_recursive_forecast_rejects_invalid_horizon(hourly_data):
    with pytest.raises(
        ValueError,
        match="positive integer",
    ):
        EnergyFeatureEngineer.generate_recursive_forecast(
            hourly_data,
            lambda features: 2.0,
            horizon=0,
        )


def test_recursive_forecast_rejects_negative_prediction(hourly_data):
    with pytest.raises(
        ValueError,
        match="non-negative",
    ):
        EnergyFeatureEngineer.generate_recursive_forecast(
            hourly_data,
            lambda features: -1.0,
            horizon=1,
        )
