import random
from datetime import datetime, timedelta

from .models import DeviceConfig


class SimulatedDevice:
    """
    Stateful simulator for electrical appliances.

    Devices maintain operating states over time instead of randomly
    changing their state on every telemetry interval.
    """

    def __init__(
        self,
        config: DeviceConfig,
        rng: random.Random | None = None,
    ) -> None:
        self.config = config
        self.rng = rng or random.Random()

        # General device state
        self.is_active = False
        self.state_initialized = False
        self.state_until: datetime | None = None

        # Washing machine state
        self.washing_cycle_start: datetime | None = None

        self.washing_phase_durations = {
            "heating": 15,
            "washing": 25,
            "rinsing": 15,
            "spinning": 10,
        }

        self.washing_cycle_duration_minutes = sum(
            self.washing_phase_durations.values()
        )

        self.washing_phase = "idle"

        # Lighting occupancy and state
        self.is_occupied = False
        self.lighting_initialized = False
        self.lights_are_on = False
        self.lighting_state_until: datetime | None = None

    def generate_power(self, timestamp: datetime) -> float:
        """
        Generate power consumption according to device behavior.

        Returns:
            Power consumption in watts.
        """

        if timestamp.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")

        device_type = self.config.device_type.lower()

        if device_type == "hvac":
            return self._simulate_hvac(timestamp)

        if device_type == "water_heater":
            return self._simulate_water_heater(timestamp)

        if device_type == "refrigerator":
            return self._simulate_refrigerator(timestamp)

        if device_type == "lighting":
            return self._simulate_lighting(timestamp)

        if device_type == "washing_machine":
            return self._simulate_washing_machine(timestamp)

        # Unknown devices use low standby consumption.
        return self._random_power(1, 5)

    def get_operating_status(self) -> tuple[str, str]:
        """
        Return the current device state and operating mode.

        Returns:
            A tuple containing (state, operating_mode).
        """

        device_type = self.config.device_type.lower()

        if device_type == "hvac":
            if self.is_active:
                return "RUNNING", "HVAC_ACTIVE"

            return "STANDBY", "HVAC_IDLE"

        if device_type == "water_heater":
            if self.is_active:
                return "RUNNING", "WATER_HEATING"

            return "STANDBY", "HEATER_IDLE"

        if device_type == "refrigerator":
            if self.is_active:
                return "RUNNING", "COMPRESSOR_CYCLE"

            return "STANDBY", "COMPRESSOR_IDLE"

        if device_type == "lighting":
            if self.lights_are_on:
                return "ON", "LIGHTING"

            return "OFF", "LIGHTS_OFF"

        if device_type == "washing_machine":
            if self.washing_phase == "idle":
                return "STANDBY", "IDLE"

            return "RUNNING", self.washing_phase.upper()

        return "UNKNOWN", "UNKNOWN"

    # --------------------------------------------------
    # General helpers
    # --------------------------------------------------

    def _random_power(
        self,
        minimum: float,
        maximum: float,
    ) -> float:
        minimum = max(0.0, minimum)
        maximum = min(maximum, self.config.rated_power_w)

        if minimum > maximum:
            return maximum

        return self.rng.uniform(minimum, maximum)

    def _initialize_state(
        self,
        timestamp: datetime,
        initial_active_probability: float = 0.0,
        inactive_minutes: tuple[int, int] = (10, 30),
        active_minutes: tuple[int, int] = (10, 30),
    ) -> None:
        if self.state_initialized:
            return

        self.is_active = (
            self.rng.random() < initial_active_probability
        )

        self.state_initialized = True

        self._schedule_next_transition(
            timestamp,
            inactive_minutes,
            active_minutes,
        )

    def _schedule_next_transition(
        self,
        timestamp: datetime,
        inactive_minutes: tuple[int, int],
        active_minutes: tuple[int, int],
    ) -> None:
        duration_range = (
            active_minutes if self.is_active else inactive_minutes
        )

        duration = self.rng.randint(
            duration_range[0],
            duration_range[1],
        )

        self.state_until = timestamp + timedelta(minutes=duration)

    def _update_cycling_state(
        self,
        timestamp: datetime,
        inactive_minutes: tuple[int, int],
        active_minutes: tuple[int, int],
        initial_active_probability: float = 0.0,
    ) -> None:
        self._initialize_state(
            timestamp=timestamp,
            initial_active_probability=initial_active_probability,
            inactive_minutes=inactive_minutes,
            active_minutes=active_minutes,
        )

        if self.state_until is None:
            return

        if timestamp >= self.state_until:
            self.is_active = not self.is_active

            self._schedule_next_transition(
                timestamp,
                inactive_minutes,
                active_minutes,
            )

    # --------------------------------------------------
    # HVAC
    # --------------------------------------------------

    def _simulate_hvac(self, timestamp: datetime) -> float:
        self._update_cycling_state(
            timestamp=timestamp,
            inactive_minutes=(10, 30),
            active_minutes=(15, 45),
            initial_active_probability=0.15,
        )

        if self.is_active:
            return self._random_power(
                self.config.rated_power_w * 0.40,
                self.config.rated_power_w,
            )

        return self._random_power(5, 30)

    # --------------------------------------------------
    # Water heater
    # --------------------------------------------------

    def _simulate_water_heater(self, timestamp: datetime) -> float:
        self._update_cycling_state(
            timestamp=timestamp,
            inactive_minutes=(20, 60),
            active_minutes=(10, 30),
            initial_active_probability=0.05,
        )

        if self.is_active:
            return self._random_power(
                self.config.rated_power_w * 0.90,
                self.config.rated_power_w,
            )

        return self._random_power(2, 10)

    # --------------------------------------------------
    # Refrigerator
    # --------------------------------------------------

    def _simulate_refrigerator(self, timestamp: datetime) -> float:
        self._update_cycling_state(
            timestamp=timestamp,
            inactive_minutes=(8, 20),
            active_minutes=(5, 15),
            initial_active_probability=0.10,
        )

        if self.is_active:
            return self._random_power(
                self.config.rated_power_w * 0.70,
                self.config.rated_power_w,
            )

        return self._random_power(3, 8)

    # --------------------------------------------------
    # Lighting
    # --------------------------------------------------

    def _simulate_lighting(self, timestamp: datetime) -> float:
        hour = timestamp.hour

        is_daytime = 6 <= hour < 18

        # Initialize occupancy and lighting state once.
        if not self.lighting_initialized:
            occupancy_probability = (
                0.20 if is_daytime else 0.75
            )

            self.is_occupied = (
                self.rng.random() < occupancy_probability
            )

            if self.is_occupied:
                light_probability = (
                    0.40 if is_daytime else 0.90
                )

                self.lights_are_on = (
                    self.rng.random() < light_probability
                )
            else:
                self.lights_are_on = False

            self.lighting_initialized = True

            # Schedule the next occupancy transition.
            if is_daytime:
                duration_minutes = self.rng.randint(30, 120)
            else:
                duration_minutes = self.rng.randint(20, 90)

            self.lighting_state_until = (
                timestamp + timedelta(minutes=duration_minutes)
            )

        # Update occupancy only when its scheduled duration expires.
        if (
            self.lighting_state_until is not None
            and timestamp >= self.lighting_state_until
        ):
            self.is_occupied = not self.is_occupied

            if self.is_occupied:
                light_probability = (
                    0.40 if is_daytime else 0.90
                )

                self.lights_are_on = (
                    self.rng.random() < light_probability
                )
            else:
                self.lights_are_on = False

            # Schedule the next occupancy transition.
            if is_daytime:
                duration_minutes = self.rng.randint(30, 120)
            else:
                duration_minutes = self.rng.randint(20, 90)

            self.lighting_state_until = (
                timestamp + timedelta(minutes=duration_minutes)
            )

        # Generate power based on the persistent lighting state.
        if self.lights_are_on:
            if is_daytime:
                return self._random_power(
                    self.config.rated_power_w * 0.10,
                    self.config.rated_power_w * 0.50,
                )

            return self._random_power(
                self.config.rated_power_w * 0.30,
                self.config.rated_power_w,
            )

        # Lights are off.
        return self._random_power(0, 10)

    # --------------------------------------------------
    # Washing machine
    # --------------------------------------------------

    def _simulate_washing_machine(
        self,
        timestamp: datetime,
    ) -> float:
        # Start a new washing cycle occasionally.
        if self.washing_cycle_start is None:
            if self.rng.random() < 0.005:
                self.washing_cycle_start = timestamp
                self.is_active = True

                self.washing_cycle_duration_minutes = sum(
                    self.washing_phase_durations.values()
                )
            else:
                self.is_active = False
                self.washing_phase = "idle"

                return self._random_power(1, 5)

        elapsed_minutes = (
            timestamp - self.washing_cycle_start
        ).total_seconds() / 60

        cycle_duration = self.washing_cycle_duration_minutes

        # End the cycle when its duration is reached.
        if elapsed_minutes >= cycle_duration:
            self.washing_cycle_start = None
            self.is_active = False
            self.washing_phase = "idle"

            return self._random_power(1, 5)

        # Determine the current washing phase.
        heating_duration = self.washing_phase_durations["heating"]
        washing_duration = self.washing_phase_durations["washing"]
        rinsing_duration = self.washing_phase_durations["rinsing"]
        spinning_duration = self.washing_phase_durations["spinning"]

        if elapsed_minutes < heating_duration:
            self.washing_phase = "heating"

            # Water heating uses high electrical power.
            return self._random_power(
                self.config.rated_power_w * 0.70,
                self.config.rated_power_w,
            )

        elif elapsed_minutes < heating_duration + washing_duration:
            self.washing_phase = "washing"

            # Washing motor operates at relatively low power.
            return self._random_power(
                self.config.rated_power_w * 0.15,
                self.config.rated_power_w * 0.35,
            )

        elif (
            elapsed_minutes
            < heating_duration + washing_duration + rinsing_duration
        ):
            self.washing_phase = "rinsing"

            # Water pump and motor use moderate power.
            return self._random_power(
                self.config.rated_power_w * 0.30,
                self.config.rated_power_w * 0.50,
            )

        else:
            self.washing_phase = "spinning"

            # Spin cycle uses higher motor power.
            return self._random_power(
                self.config.rated_power_w * 0.60,
                self.config.rated_power_w,
            )