
"""Business logic for household energy forecasting."""

from pathlib import Path
from typing import Callable, Optional

import pandas as pd

from backend.app.ml.data_preparation import EnergyDataPreparator
from backend.app.ml.feature_engineering import EnergyFeatureEngineer
from backend.app.ml.forecasting_model import EnergyForecastingModel
from backend.app.services.energy_service import EnergyService


class ForecastModelUnavailableError(RuntimeError):
    """Raised when no trained forecasting model is available."""


class InsufficientForecastDataError(ValueError):
    """Raised when recent readings cannot produce forecast features."""


class ForecastingService:
    """Generate household energy forecasts."""

    FORECAST_HORIZONS = {
        "24h": 24,
        "7d": 168,
        "30d": 720,
    }

    def __init__(
        self,
        energy_service: Optional[EnergyService] = None,
        model_path: Optional[str] = None,
        model_loader: Optional[Callable] = None,
    ):
        self.energy_service = energy_service or EnergyService()

        self.model_path = (
            Path(model_path)
            if model_path
            else Path(__file__).parent.parent
            / "ml"
            / "models"
            / EnergyForecastingModel.MODEL_FILENAME
        )

        self.model_loader = model_loader or EnergyForecastingModel.load

    def _get_historical_household_data(
        self,
        start: str = "-30d",
    ) -> pd.DataFrame:
        """Retrieve and prepare hourly household consumption."""

        records = self.energy_service.get_energy_history(
            start=start,
            window="1h",
        )

        if not records:
            raise InsufficientForecastDataError(
                "No recent historical energy readings are available."
            )

        try:
            raw_data = pd.DataFrame(records)

            cleaned_data = EnergyDataPreparator.clean_energy_data(
                raw_data
            )

            household_data = (
                EnergyDataPreparator.aggregate_household_energy(
                    cleaned_data
                )
            )

            if household_data.empty:
                raise ValueError("No usable household energy data.")

            return household_data

        except (ValueError, KeyError) as exc:
            raise InsufficientForecastDataError(
                "Unable to prepare historical household energy data."
            ) from exc

    def _load_model(self):
        """Load the saved Random Forest forecasting model."""

        try:
            return self.model_loader(str(self.model_path))

        except FileNotFoundError as exc:
            raise ForecastModelUnavailableError(
                "The forecasting model has not been trained yet."
            ) from exc

    def get_next_hour_forecast(self) -> dict:
        """Forecast total household energy consumption for the next hour."""

        household_data = self._get_historical_household_data(
            start="-7d"
        )

        try:
            prediction_features = (
                EnergyFeatureEngineer.create_prediction_features(
                    household_data
                )
            )

            model = self._load_model()

            prediction = model.predict(prediction_features)

            predicted_energy_kwh = max(
                float(prediction[0]),
                0.0,
            )

            target_time = prediction_features.iloc[0]["target_time"]

            return {
                "target_time": target_time.to_pydatetime(),
                "predicted_energy_kwh": round(
                    predicted_energy_kwh,
                    4,
                ),
                "unit": "kWh",
                "model": "Random Forest",
            }

        except ForecastModelUnavailableError:
            raise

        except (ValueError, KeyError) as exc:
            raise InsufficientForecastDataError(
                "Not enough consecutive hourly readings to generate a forecast."
            ) from exc

    def get_multi_horizon_forecast(
        self,
        horizon: int = 24,
    ) -> dict:
        """
        Generate recursive hourly predictions.

        Supported horizons:
        24 hours, 7 days and 30 days.
        """

        if (
            not isinstance(horizon, int)
            or isinstance(horizon, bool)
            or horizon not in self.FORECAST_HORIZONS.values()
        ):
            raise ValueError(
                "Supported forecast horizons are 24, 168 and 720 hours."
            )

        household_data = self._get_historical_household_data(
            start="-30d"
        )

        try:
            model = self._load_model()

            def predictor(features):
                prediction = model.predict(features)
                return float(prediction[0])

            forecast_data = (
                EnergyFeatureEngineer.generate_recursive_forecast(
                    dataframe=household_data,
                    predictor=predictor,
                    horizon=horizon,
                )
            )

            records = []

            for _, row in forecast_data.iterrows():
                records.append({
                    "target_time": row["target_time"].to_pydatetime(),
                    "predicted_energy_kwh": round(
                        float(row["predicted_energy_kwh"]),
                        4,
                    ),
                })

            total_energy = sum(
                item["predicted_energy_kwh"]
                for item in records
            )

            return {
                "horizon_hours": horizon,
                "total_predicted_energy_kwh": round(
                    total_energy,
                    4,
                ),
                "average_hourly_energy_kwh": round(
                    total_energy / horizon,
                    4,
                ),
                "unit": "kWh",
                "model": "Random Forest",
                "forecast_type": "Recursive",
                "forecasts": records,
            }

        except ForecastModelUnavailableError:
            raise

        except (ValueError, KeyError) as exc:
            raise InsufficientForecastDataError(
                "Unable to generate the requested forecast. "
                "Check historical data continuity and model features."
            ) from exc

    def close(self) -> None:
        """Close the energy service and its database connection."""

        self.energy_service.close()
