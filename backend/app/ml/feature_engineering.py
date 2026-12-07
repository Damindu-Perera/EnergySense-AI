
"""Feature engineering for hourly household energy forecasting."""

import numpy as np
import pandas as pd


class EnergyFeatureEngineer:
    """Create time-based and historical features for one-hour-ahead forecasts."""

    REQUIRED_COLUMNS = {"time", "energy_kwh"}

    FEATURE_COLUMNS = [
        "hour_sin",
        "hour_cos",
        "day_of_week_sin",
        "day_of_week_cos",
        "is_weekend",
        "lag_1",
        "lag_2",
        "lag_24",
        "rolling_mean_3",
        "rolling_mean_24",
    ]

    OUTPUT_COLUMNS = ["target_time", *FEATURE_COLUMNS, "target_energy_kwh"]

    @classmethod
    def create_features(cls, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Create features to predict the next hour's energy consumption."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if dataframe.empty:
            return pd.DataFrame(columns=cls.OUTPUT_COLUMNS)

        missing_columns = cls.REQUIRED_COLUMNS - set(dataframe.columns)
        if missing_columns:
            raise ValueError(
                f"Dataframe is missing required columns: {sorted(missing_columns)}"
            )

        data = dataframe[["time", "energy_kwh"]].copy()

        data["time"] = pd.to_datetime(
            data["time"], utc=True, errors="coerce"
        )
        data["energy_kwh"] = pd.to_numeric(
            data["energy_kwh"], errors="coerce"
        )

        data = data.dropna(subset=["time", "energy_kwh"])
        data = data[data["energy_kwh"] >= 0]

        if data.empty:
            return pd.DataFrame(columns=cls.OUTPUT_COLUMNS)

        # Combine duplicate hourly observations if present.
        data = (
            data.groupby("time", as_index=True)["energy_kwh"]
            .sum()
            .sort_index()
        )

        # Create a complete hourly timeline. Missing hours remain NaN.
        hourly_index = pd.date_range(
            start=data.index.min(),
            end=data.index.max(),
            freq="1h",
            tz="UTC",
        )

        energy = data.reindex(hourly_index)

        # The target is the next hour's consumption.
        target = energy.shift(-1)
        target_time = energy.index + pd.Timedelta(hours=1)

        # Calendar features describe the hour being predicted.
        hour = target_time.hour
        day_of_week = target_time.day_of_week

        features = pd.DataFrame(index=energy.index)

        features["hour_sin"] = np.sin(2 * np.pi * hour / 24)
        features["hour_cos"] = np.cos(2 * np.pi * hour / 24)

        features["day_of_week_sin"] = np.sin(
            2 * np.pi * day_of_week / 7
        )
        features["day_of_week_cos"] = np.cos(
            2 * np.pi * day_of_week / 7
        )

        features["is_weekend"] = (day_of_week >= 5).astype(int)

        # Historical features use only readings available at prediction time.
        features["lag_1"] = energy
        features["lag_2"] = energy.shift(1)
        features["lag_24"] = energy.shift(23)

        features["rolling_mean_3"] = energy.rolling(
            window=3, min_periods=3
        ).mean()

        features["rolling_mean_24"] = energy.rolling(
            window=24, min_periods=24
        ).mean()

        result = features.copy()
        result.insert(0, "target_time", target_time)
        result["target_energy_kwh"] = target

        # Remove rows with missing historical features or targets.
        result = result.dropna(
            subset=[*cls.FEATURE_COLUMNS, "target_energy_kwh"]
        )

        return result[cls.OUTPUT_COLUMNS].reset_index(drop=True)
