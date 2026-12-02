
from typing import Optional

from backend.app.repositories.influxdb_repository import (
    InfluxDBRepository,
)


class EnergyService:
    """Business logic for EnergySense AI energy monitoring."""

    ACTIVE_STATES = {"RUNNING", "ON"}

    def __init__(
        self,
        repository: Optional[InfluxDBRepository] = None,
    ):
        """
        Initialize EnergyService.

        A repository can be injected for testing.
        Otherwise, a new InfluxDBRepository is created.
        """
        self.repository = repository or InfluxDBRepository()

    def get_latest_readings(
        self,
        lookback: str = "-30d",
    ) -> list[dict]:
        """Return the latest telemetry reading for each device."""

        return self.repository.get_latest_readings(
            lookback=lookback,
        )

    def get_current_power_summary(
        self,
        lookback: str = "-30d",
    ) -> dict:
        """
        Calculate a summary of current energy consumption.

        Active devices are determined by their reported state:
        RUNNING and ON count as active.
        STANDBY, OFF and UNKNOWN do not count as active.
        """

        readings = self.get_latest_readings(
            lookback=lookback,
        )

        if not readings:
            return {
                "total_power_w": 0.0,
                "average_power_w": 0.0,
                "device_count": 0,
                "active_device_count": 0,
                "highest_consuming_device": None,
                "highest_consuming_device_power_w": 0.0,
                "devices": [],
            }

        total_power = sum(
            float(reading.get("power_w") or 0)
            for reading in readings
        )

        average_power = total_power / len(readings)

        active_devices = [
            reading
            for reading in readings
            if str(reading.get("state") or "UNKNOWN").strip().upper()
            in self.ACTIVE_STATES
        ]

        highest_consuming_device = max(
            readings,
            key=lambda reading: float(
                reading.get("power_w") or 0
            ),
        )

        return {
            "total_power_w": round(total_power, 2),
            "average_power_w": round(average_power, 2),
            "device_count": len(readings),
            "active_device_count": len(active_devices),
            "highest_consuming_device": (
                highest_consuming_device.get("device_id")
            ),
            "highest_consuming_device_power_w": round(
                float(
                    highest_consuming_device.get("power_w") or 0
                ),
                2,
            ),
            "devices": readings,
        }

    def get_device_history(
        self,
        device_id: str,
        start: str = "-24h",
    ) -> list[dict]:
        """Return historical telemetry for a specific device."""

        return self.repository.get_device_readings(
            device_id=device_id,
            start=start,
        )

    def close(self) -> None:
        """Close the repository connection."""

        self.repository.close()
