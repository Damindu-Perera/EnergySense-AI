
from datetime import datetime

from pydantic import BaseModel, Field


class EnergyForecastResponse(BaseModel):
    target_time: datetime
    predicted_energy_kwh: float = Field(ge=0)
    unit: str = "kWh"
    model: str


class EnergyForecastPoint(BaseModel):
    target_time: datetime
    predicted_energy_kwh: float = Field(ge=0)


class MultiHorizonForecastResponse(BaseModel):
    horizon_hours: int
    total_predicted_energy_kwh: float = Field(ge=0)
    average_hourly_energy_kwh: float = Field(ge=0)
    unit: str = "kWh"
    model: str
    forecast_type: str
    forecasts: list[EnergyForecastPoint]
