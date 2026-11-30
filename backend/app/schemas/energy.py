from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TelemetryReadingResponse(BaseModel):
    """API response representing one telemetry reading."""

    time: Optional[datetime] = None
    site_id: Optional[str] = None
    device_id: str
    device_type: Optional[str] = None

    power_w: Optional[float] = None
    voltage_v: Optional[float] = None
    current_a: Optional[float] = None
    energy_wh: Optional[float] = None
    frequency_hz: Optional[float] = None
    power_factor: Optional[float] = None

    # Device status metadata
    state: str = "UNKNOWN"
    operating_mode: str = "UNKNOWN"


class EnergySummaryResponse(BaseModel):
    """API response containing current energy consumption summary."""

    total_power_w: float = Field(ge=0)
    average_power_w: float = Field(ge=0)

    device_count: int = Field(ge=0)
    active_device_count: int = Field(ge=0)

    highest_consuming_device: Optional[str] = None
    highest_consuming_device_power_w: float = Field(ge=0)

    devices: list[TelemetryReadingResponse] = Field(
        default_factory=list
    )