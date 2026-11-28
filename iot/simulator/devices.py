import random
from datetime import datetime

from .models import DeviceConfig


class SimulatedDevice:
    """
    Simulates the behavior and power consumption of an electrical device.
    """

    def __init__(
        self,
        config: DeviceConfig,
        rng: random.Random | None = None,
    ) -> None:
        self.config = config
        self.rng = rng or random.Random()

        self.is_active = False
        self.washing_cycle_start: datetime | None = None

    def generate_power(self, timestamp: datetime) -> float:
        """
        Generate power consumption based on device type and time.

        Returns:
            Power consumption in watts.
        """

        device_type = self.config.device_type.lower()

        if device_type == "hvac":
            return self._simulate_hvac()

        if device_type == "water_heater":
            return self._simulate_water_heater()

        if device_type == "refrigerator":
            return self._simulate_refrigerator()

        if device_type == "lighting":
            return self._simulate_lighting(timestamp)

        if device_type == "washing_machine":
            return self._simulate_washing_machine(timestamp)

        # Unknown device: generate low standby consumption.
        return self._random_power(1, 5)

    def _random_power(self, minimum: float, maximum: float) -> float:
        return self.rng.uniform(minimum, maximum)

    # ─────────────────────────────────────────────
    # HVAC
    # ─────────────────────────────────────────────

    def _simulate_hvac(self) -> float:
        """
        HVAC cycles between active and inactive states.
        """

        if self.is_active:
            # HVAC has a chance to switch off each simulation cycle.
            if self.rng.random() < 0.10:
                self.is_active = False
                return self._random_power(5, 30)

            return self._random_power(
                self.config.rated_power_w * 0.40,
                self.config.rated_power_w,
            )

        # When inactive, HVAC may start operating.
        if self.rng.random() < 0.08:
            self.is_active = True

            return self._random_power(
                self.config.rated_power_w * 0.40,
                self.config.rated_power_w,
            )

        return self._random_power(5, 30)

    # ─────────────────────────────────────────────
    # Water Heater
    # ─────────────────────────────────────────────

    def _simulate_water_heater(self) -> float:
        """
        Water heater periodically switches on to heat water.
        """

        if self.is_active:
            if self.rng.random() < 0.04:
                self.is_active = False
                return self._random_power(2, 10)

            return self._random_power(
                self.config.rated_power_w * 0.90,
                self.config.rated_power_w,
            )

        if self.rng.random() < 0.03:
            self.is_active = True

            return self._random_power(
                self.config.rated_power_w * 0.90,
                self.config.rated_power_w,
            )

        return self._random_power(2, 10)

    # ─────────────────────────────────────────────
    # Refrigerator
    # ─────────────────────────────────────────────

    def _simulate_refrigerator(self) -> float:
        """
        Refrigerator compressor cycles on and off.
        """

        if self.is_active:
            if self.rng.random() < 0.12:
                self.is_active = False
                return self._random_power(3, 8)

            return self._random_power(
                self.config.rated_power_w * 0.70,
                self.config.rated_power_w,
            )

        if self.rng.random() < 0.15:
            self.is_active = True

            return self._random_power(
                self.config.rated_power_w * 0.70,
                self.config.rated_power_w,
            )

        return self._random_power(3, 8)

    # ─────────────────────────────────────────────
    # Lighting
    # ─────────────────────────────────────────────

    def _simulate_lighting(self, timestamp: datetime) -> float:
        """
        Lighting consumption depends on time of day.
        """

        hour = timestamp.hour

        # Lights are more likely to be used during evening/night.
        if 6 <= hour < 18:
            if self.rng.random() < 0.10:
                return self._random_power(
                    self.config.rated_power_w * 0.20,
                    self.config.rated_power_w,
                )

            return self._random_power(0, 10)

        return self._random_power(
            self.config.rated_power_w * 0.30,
            self.config.rated_power_w,
        )

    # ─────────────────────────────────────────────
    # Washing Machine
    # ─────────────────────────────────────────────

    def _simulate_washing_machine(
        self,
        timestamp: datetime,
    ) -> float:
        """
        Simulates a washing machine through simplified operating phases.
        """

        if self.washing_cycle_start is None:
            # Small chance of a new washing cycle starting.
            if self.rng.random() < 0.005:
                self.washing_cycle_start = timestamp
                self.is_active = True

            else:
                return self._random_power(1, 5)

        elapsed_minutes = (
            timestamp - self.washing_cycle_start
        ).total_seconds() / 60

        # Washing cycle lasts approximately 60 minutes.
        if elapsed_minutes >= 60:
            self.washing_cycle_start = None
            self.is_active = False

            return self._random_power(1, 5)

        # Phase 1: Water heating (0–15 minutes)
        if elapsed_minutes < 15:
            return self._random_power(
                self.config.rated_power_w * 0.70,
                self.config.rated_power_w,
            )

        # Phase 2: Washing (15–40 minutes)
        if elapsed_minutes < 40:
            return self._random_power(
                self.config.rated_power_w * 0.15,
                self.config.rated_power_w * 0.35,
            )

        # Phase 3: Spinning (40–55 minutes)
        if elapsed_minutes < 55:
            return self._random_power(
                self.config.rated_power_w * 0.40,
                self.config.rated_power_w * 0.70,
            )

        # Phase 4: Finishing (55–60 minutes)
        return self._random_power(
            self.config.rated_power_w * 0.05,
            self.config.rated_power_w * 0.15,
        )