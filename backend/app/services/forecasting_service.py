
"""Business logic for next-hour household energy forecasting."""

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
    """Generate next-hour household energy forecasts."""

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

    def get_next_hour_forecast(self) -> dict:
        """Forecast total household energy consumption for the next hour."""

        records = self.energy_service.get_energy_history(
            start="-7d",
            window="1h",
        )

        if not records:
            raise InsufficientForecastDataError(
                "No recent historical energy readings are available."
            )

        raw_data = pd.DataFrame(records)

        try:
            cleaned_data = EnergyDataPreparator.clean_energy_data(raw_data)
            household_data = (
                EnergyDataPreparator.aggregate_household_energy(cleaned_data)
            )

            prediction_features = (
                EnergyFeatureEngineer.create_prediction_features(
                    household_data
                )
            )
        except (ValueError, KeyError) as exc:
            raise InsufficientForecastDataError(
                "Not enough consecutive hourly readings to generate a forecast."
            ) from exc

        try:
            model = self.model_loader(str(self.model_path))
        except FileNotFoundError as exc:
            raise ForecastModelUnavailableError(
                "The forecasting model has not been trained yet."
            ) from exc

        prediction = model.predict(prediction_features)
        predicted_energy_kwh = max(float(prediction[0]), 0.0)
        target_time = prediction_features.iloc[0]["target_time"]

        return {
            "target_time": target_time.to_pydatetime(),
            "predicted_energy_kwh": round(predicted_energy_kwh, 4),
            "unit": "kWh",
            "model": "Random Forest",
        }

    def close(self) -> None:
        """Close the energy service and its database connection."""

        self.energy_service.close()
