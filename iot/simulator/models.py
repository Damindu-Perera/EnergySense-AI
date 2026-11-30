from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class DeviceConfig:
    """
    Configuration describing a simulated electrical device.
    """

    device_id: str
    name: str
    device_type: str
    location: str
    rated_power_w: float
    power_factor: float = 0.95

    def __post_init__(self) -> None:
        if not self.device_id:
            raise ValueError("device_id cannot be empty")

        if self.rated_power_w <= 0:
            raise ValueError("rated_power_w must be greater than zero")

        if not 0 < self.power_factor <= 1:
            raise ValueError("power_factor must be between 0 and 1")


@dataclass
class TelemetryReading:
    """
    Represents one simulated electrical measurement.
    """

    schema_version: str
    site_id: str
    device_id: str
    timestamp: datetime
    power_w: float
    voltage_v: float
    current_a: float
    energy_wh: float
    frequency_hz: float
    power_factor: float

    # Device status metadata
    state: str = "UNKNOWN"
    operating_mode: str = "UNKNOWN"

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")

    def to_dict(self) -> dict:
        """
        Convert the telemetry reading into a JSON-compatible dictionary.
        """

        reading_dict = asdict(self)

        reading_dict["timestamp"] = self.timestamp.astimezone(
            timezone.utc
        ).isoformat()

        return reading_dict

    def to_json(self) -> str:
        """
        Convert the telemetry reading into a JSON string.
        """

        import json

        return json.dumps(self.to_dict(), indent=2)