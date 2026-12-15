
"""Feature engineering for hourly household energy forecasting."""

import numpy as np
import pandas as pd


class EnergyFeatureEngineer:
    """Create features for one-hour-ahead energy predictions."""

    REQUIRED_COLUMNS = {"time", "energy_kwh"}

    FEATURE_COLUMNS = [
        "hour_sin",
        "hour_cos",
        "day_of_week_sin",
        "day_of_week_cos",
        "is_weekend",
        "lag_1",
        "lag_2",
        "rolling_mean_3",
    ]

    OUTPUT_COLUMNS = [
        "target_time",
        *FEATURE_COLUMNS,
        "target_energy_kwh",
    ]

    @classmethod
    def _prepare_hourly_data(cls, dataframe: pd.DataFrame) -> pd.Series:
        """Validate, clean and create an hour-aligned energy timeline."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        missing_columns = cls.REQUIRED_COLUMNS - set(dataframe.columns)

        if missing_columns:
            raise ValueError(
                f"Dataframe is missing required columns: "
                f"{sorted(missing_columns)}"
            )

        data = dataframe[["time", "energy_kwh"]].copy()

        data["time"] = pd.to_datetime(
            data["time"],
            utc=True,
            errors="coerce",
        )

        data["energy_kwh"] = pd.to_numeric(
            data["energy_kwh"],
            errors="coerce",
        )

        data = data.dropna(subset=["time", "energy_kwh"])

        data = data[
            np.isfinite(data["energy_kwh"])
            & (data["energy_kwh"] >= 0)
        ]

        if data.empty:
            return pd.Series(dtype=float, name="energy_kwh")

        data["time"] = data["time"].dt.floor("h")

        data = (
            data.groupby("time")["energy_kwh"]
            .sum()
            .sort_index()
        )

        hourly_index = pd.date_range(
            start=data.index.min(),
            end=data.index.max(),
            freq="1h",
        )

        return data.reindex(hourly_index)

    @classmethod
    def _create_time_features(
        cls,
        target_time: pd.Timestamp,
    ) -> dict:
        """Create cyclical calendar features for the prediction hour."""

        hour = target_time.hour
        day_of_week = target_time.day_of_week

        return {
            "hour_sin": float(np.sin(2 * np.pi * hour / 24)),
            "hour_cos": float(np.cos(2 * np.pi * hour / 24)),
            "day_of_week_sin": float(
                np.sin(2 * np.pi * day_of_week / 7)
            ),
            "day_of_week_cos": float(
                np.cos(2 * np.pi * day_of_week / 7)
            ),
            "is_weekend": int(day_of_week >= 5),
        }

    @classmethod
    def create_features(
        cls,
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:
        """Create historical training features for one-hour-ahead forecasts."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if dataframe.empty:
            return pd.DataFrame(columns=cls.OUTPUT_COLUMNS)

        energy = cls._prepare_hourly_data(dataframe)

        if energy.empty:
            return pd.DataFrame(columns=cls.OUTPUT_COLUMNS)

        target = energy.shift(-1)
        target_times = energy.index + pd.Timedelta(hours=1)

        features = pd.DataFrame(index=energy.index)

        features["hour_sin"] = np.sin(
            2 * np.pi * target_times.hour / 24
        )

        features["hour_cos"] = np.cos(
            2 * np.pi * target_times.hour / 24
        )

        features["day_of_week_sin"] = np.sin(
            2 * np.pi * target_times.day_of_week / 7
        )

        features["day_of_week_cos"] = np.cos(
            2 * np.pi * target_times.day_of_week / 7
        )

        features["is_weekend"] = (
            target_times.day_of_week >= 5
        ).astype(int)

        features["lag_1"] = energy
        features["lag_2"] = energy.shift(1)

        features["rolling_mean_3"] = energy.rolling(
            window=3,
            min_periods=3,
        ).mean()

        result = features.copy()

        result.insert(0, "target_time", target_times)
        result["target_energy_kwh"] = target

        result = result.dropna(
            subset=[
                *cls.FEATURE_COLUMNS,
                "target_energy_kwh",
            ]
        )

        return result[cls.OUTPUT_COLUMNS].reset_index(drop=True)

    @classmethod
    def create_prediction_features(
        cls,
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:
        """Generate features for predicting the next hour."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if dataframe.empty:
            raise ValueError("Historical energy data cannot be empty.")

        hourly_energy = cls._prepare_hourly_data(dataframe)

        if len(hourly_energy) < 3:
            raise ValueError(
                "Three consecutive hourly energy readings are required "
                "to generate a forecast."
            )

        recent_values = hourly_energy.iloc[-3:]

        if recent_values.isna().any():
            raise ValueError(
                "Three consecutive hourly energy readings are required "
                "to generate a forecast."
            )

        time_differences = (
            recent_values.index[1:] - recent_values.index[:-1]
        )

        if not (
            time_differences == pd.Timedelta(hours=1)
        ).all():
            raise ValueError(
                "Three consecutive hourly energy readings are required "
                "to generate a forecast."
            )

        latest_time = recent_values.index[-1]
        target_time = latest_time + pd.Timedelta(hours=1)

        values = recent_values.to_numpy(dtype=float)

        features = cls._create_time_features(target_time)

        features.update({
            "lag_1": float(values[-1]),
            "lag_2": float(values[-2]),
            "rolling_mean_3": float(values.mean()),
        })

        return pd.DataFrame(
            [{
                "target_time": target_time,
                **features,
            }],
            columns=[
                "target_time",
                *cls.FEATURE_COLUMNS,
            ],
        )

    @classmethod
    def generate_recursive_forecast(
        cls,
        dataframe: pd.DataFrame,
        predictor,
        horizon: int = 24,
    ) -> pd.DataFrame:
        """
        Generate recursive household energy predictions.

        Each prediction becomes an input for the following hour.
        """

        if (
            not isinstance(horizon, int)
            or isinstance(horizon, bool)
            or horizon < 1
        ):
            raise ValueError(
                "Forecast horizon must be a positive integer."
            )

        if not callable(predictor):
            raise TypeError("Predictor must be callable.")

        prediction_features = cls.create_prediction_features(dataframe)

        hourly_energy = cls._prepare_hourly_data(dataframe).copy()

        predictions = []

        for _ in range(horizon):

            # Predict the next hour.
            prediction = predictor(prediction_features)

            predicted_value = float(prediction)

            if (
                not np.isfinite(predicted_value)
                or predicted_value < 0
            ):
                raise ValueError(
                    "Predictions must be finite and non-negative."
                )

            target_time = prediction_features.iloc[0]["target_time"]

            predictions.append({
                "target_time": target_time,
                "predicted_energy_kwh": predicted_value,
            })

            # Add the prediction to the hourly timeline.
            hourly_energy.loc[target_time] = predicted_value

            # Generate features for the following hour.
            latest_values = hourly_energy.iloc[-3:]

            if latest_values.isna().any():
                raise ValueError(
                    "Cannot generate recursive forecast from missing data."
                )

            next_target_time = (
                hourly_energy.index[-1] + pd.Timedelta(hours=1)
            )

            features = cls._create_time_features(next_target_time)

            values = latest_values.to_numpy(dtype=float)

            features.update({
                "lag_1": float(values[-1]),
                "lag_2": float(values[-2]),
                "rolling_mean_3": float(values.mean()),
            })

            prediction_features = pd.DataFrame(
                [{
                    "target_time": next_target_time,
                    **features,
                }],
                columns=[
                    "target_time",
                    *cls.FEATURE_COLUMNS,
                ],
            )

        return pd.DataFrame(predictions)
