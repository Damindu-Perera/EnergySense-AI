from datetime import datetime, timezone
from typing import List

from .devices import SimulatedDevice
from .models import TelemetryReading


class EnergySimulator:
    """
    Coordinates simulated devices and generates telemetry readings.
    """

    def __init__(
        self,
        devices: List[SimulatedDevice],
        site_id: str = "home_001",
        voltage_v: float = 230.0,
        frequency_hz: float = 50.0,
        interval_seconds: float = 5.0,
    ) -> None:
        if not devices:
            raise ValueError("At least one device must be provided")

        if voltage_v <= 0:
            raise ValueError("voltage_v must be greater than zero")

        if interval_seconds <= 0:
            raise ValueError("interval_seconds must be greater than zero")

        self.devices = devices
        self.site_id = site_id
        self.voltage_v = voltage_v
        self.frequency_hz = frequency_hz
        self.interval_seconds = interval_seconds

    def generate_readings(
        self,
        timestamp: datetime | None = None,
    ) -> List[TelemetryReading]:
        """
        Generate one telemetry reading for every simulated device.

        Args:
            timestamp: Optional timestamp for this simulation cycle.
                      If omitted, the current UTC time is used.

        Returns:
            A list of TelemetryReading objects.
        """

        if timestamp is None:
            timestamp = datetime.now(timezone.utc)

        if timestamp.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")

        readings = []

        for device in self.devices:
            power_w = device.generate_power(timestamp)

            # Get the device's current state and operating mode.
            state, operating_mode = device.get_operating_status()

            # Calculate current using real power, voltage and power factor.
            current_a = power_w / (
                self.voltage_v * device.config.power_factor
            )

            # Calculate energy consumed during this simulation interval.
            energy_wh = (
                power_w * self.interval_seconds / 3600
            )

            reading = TelemetryReading(
                schema_version="1.0",
                site_id=self.site_id,
                device_id=device.config.device_id,
                timestamp=timestamp,
                power_w=round(power_w, 2),
                voltage_v=round(self.voltage_v, 2),
                current_a=round(current_a, 3),
                energy_wh=round(energy_wh, 4),
                frequency_hz=self.frequency_hz,
                power_factor=device.config.power_factor,
                state=state,
                operating_mode=operating_mode,
            )

            readings.append(reading)

        return readings

    def total_power(
        self,
        readings: List[TelemetryReading],
    ) -> float:
        """
        Calculate the total power consumption of all readings.
        """

        return round(
            sum(reading.power_w for reading in readings),
            2,
        )

    def total_energy(
        self,
        readings: List[TelemetryReading],
    ) -> float:
        """
        Calculate the total energy consumed during this cycle.
        """

        return round(
            sum(reading.energy_wh for reading in readings),
            4,
        )