
"""Pydantic schemas for energy forecasting."""

from datetime import datetime

from pydantic import BaseModel, Field


class EnergyForecastResponse(BaseModel):
    """Next-hour household energy forecast."""

    target_time: datetime
    predicted_energy_kwh: float = Field(ge=0)
    unit: str = "kWh"
    model: str
