
"""Prepare historical household energy data for machine learning."""

from typing import Optional

import pandas as pd

from backend.app.services.energy_service import EnergyService


class EnergyDataPreparator:
    """Retrieve, validate and aggregate historical energy data."""

    REQUIRED_COLUMNS = {
        "time",
        "device_id",
        "energy_wh",
    }

    def __init__(
        self,
        service: Optional[EnergyService] = None,
    ):
        self.service = service or EnergyService()

    def fetch_energy_history(
        self,
        start: str = "-30d",
        window: str = "1h",
    ) -> pd.DataFrame:
        """Retrieve historical energy readings from InfluxDB."""

        records = self.service.get_energy_history(
            start=start,
            window=window,
        )

        if not records:
            return pd.DataFrame(
                columns=[
                    "time",
                    "energy_wh",
                    "energy_kwh",
                ]
            )

        dataframe = pd.DataFrame(records)

        missing_columns = self.REQUIRED_COLUMNS - set(dataframe.columns)

        if missing_columns:
            raise ValueError(
                f"Historical data is missing columns: "
                f"{sorted(missing_columns)}"
            )

        return dataframe

    @staticmethod
    def clean_energy_data(
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:
        """Validate and clean raw energy records."""

        if dataframe.empty:
            return pd.DataFrame(
                columns=[
                    "time",
                    "energy_wh",
                    "energy_kwh",
                ]
            )

        missing_columns = EnergyDataPreparator.REQUIRED_COLUMNS - set(
            dataframe.columns
        )

        if missing_columns:
            raise ValueError(
                f"Historical data is missing columns: "
                f"{sorted(missing_columns)}"
            )

        cleaned = dataframe.copy()

        cleaned["time"] = pd.to_datetime(
            cleaned["time"],
            utc=True,
            errors="coerce",
        )

        cleaned["energy_wh"] = pd.to_numeric(
            cleaned["energy_wh"],
            errors="coerce",
        )

        cleaned = cleaned.dropna(
            subset=["time", "energy_wh", "device_id"]
        )

        cleaned = cleaned[
            cleaned["energy_wh"] >= 0
        ]

        if cleaned.empty:
            return pd.DataFrame(
                columns=[
                    "time",
                    "energy_wh",
                    "energy_kwh",
                ]
            )

        cleaned["energy_kwh"] = (
            cleaned["energy_wh"] / 1000
        )

        return cleaned.sort_values(
            ["time", "device_id"]
        ).reset_index(drop=True)

    @staticmethod
    def aggregate_household_energy(
        dataframe: pd.DataFrame,
    ) -> pd.DataFrame:
        """Combine device energy into hourly household consumption."""

        if dataframe.empty:
            return pd.DataFrame(
                columns=[
                    "time",
                    "energy_wh",
                    "energy_kwh",
                ]
            )

        required = {"time", "energy_wh"}

        if not required.issubset(dataframe.columns):
            raise ValueError(
                "Dataframe must contain time and energy_wh columns."
            )

        aggregated = (
            dataframe.groupby("time", as_index=False)
            ["energy_wh"]
            .sum()
            .sort_values("time")
            .reset_index(drop=True)
        )

        aggregated["energy_kwh"] = (
            aggregated["energy_wh"] / 1000
        )

        return aggregated

    @staticmethod
    def identify_missing_hours(
        dataframe: pd.DataFrame,
    ) -> pd.DatetimeIndex:
        """Identify missing hourly timestamps."""

        if dataframe.empty:
            return pd.DatetimeIndex([])

        timestamps = pd.DatetimeIndex(
            pd.to_datetime(dataframe["time"], utc=True)
        ).drop_duplicates().sort_values()

        expected = pd.date_range(
            start=timestamps.min(),
            end=timestamps.max(),
            freq="1h",
        )

        return expected.difference(timestamps)

    def prepare_household_dataset(
        self,
        start: str = "-30d",
        window: str = "1h",
    ) -> pd.DataFrame:
        """Fetch, clean and aggregate household energy consumption."""

        raw_data = self.fetch_energy_history(
            start=start,
            window=window,
        )

        cleaned_data = self.clean_energy_data(raw_data)

        return self.aggregate_household_energy(
            cleaned_data
        )

    def close(self) -> None:
        """Close the underlying energy service."""

        self.service.close()
