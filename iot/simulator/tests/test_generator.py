import random
from datetime import datetime, timezone

import pytest

from iot.simulator.devices import SimulatedDevice
from iot.simulator.generator import EnergySimulator
from iot.simulator.models import DeviceConfig


# --------------------------------------------------
# Test Helpers
# --------------------------------------------------


def create_devices():
    """Create a collection of deterministic simulated devices."""

    configs = [
        DeviceConfig(
            device_id="hvac_001",
            name="HVAC System",
            device_type="hvac",
            location="Living Room",
            rated_power_w=3500,
            power_factor=0.95,
        ),
        DeviceConfig(
            device_id="fridge_001",
            name="Refrigerator",
            device_type="refrigerator",
            location="Kitchen",
            rated_power_w=200,
            power_factor=0.85,
        ),
        DeviceConfig(
            device_id="light_001",
            name="Lighting",
            device_type="lighting",
            location="Main Floor",
            rated_power_w=500,
            power_factor=0.98,
        ),
    ]

    return [
        SimulatedDevice(
            config=config,
            rng=random.Random(42),
        )
        for config in configs
    ]


def create_simulator(
    interval_seconds=5.0,
):
    """Create a simulator for testing."""

    return EnergySimulator(
        devices=create_devices(),
        site_id="test_home_001",
        voltage_v=230.0,
        frequency_hz=50.0,
        interval_seconds=interval_seconds,
    )


# --------------------------------------------------
# Simulator Initialization Tests
# --------------------------------------------------


def test_simulator_creation():
    """Test that a simulator can be created successfully."""

    simulator = create_simulator()

    assert simulator.site_id == "test_home_001"
    assert simulator.voltage_v == 230.0
    assert simulator.frequency_hz == 50.0
    assert simulator.interval_seconds == 5.0
    assert len(simulator.devices) == 3


def test_simulator_rejects_empty_device_list():
    """A simulator must contain at least one device."""

    with pytest.raises(
        ValueError,
        match="At least one device must be provided",
    ):
        EnergySimulator(devices=[])


def test_simulator_rejects_invalid_voltage():
    """Voltage must be greater than zero."""

    with pytest.raises(
        ValueError,
        match="voltage_v must be greater than zero",
    ):
        EnergySimulator(
            devices=create_devices(),
            voltage_v=0,
        )


def test_simulator_rejects_invalid_interval():
    """Simulation interval must be greater than zero."""

    with pytest.raises(
        ValueError,
        match="interval_seconds must be greater than zero",
    ):
        EnergySimulator(
            devices=create_devices(),
            interval_seconds=0,
        )


# --------------------------------------------------
# Telemetry Generation Tests
# --------------------------------------------------


def test_generate_readings_returns_one_reading_per_device():
    """Each configured device should generate one reading."""

    simulator = create_simulator()

    timestamp = datetime(
        2026,
        11,
        29,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    readings = simulator.generate_readings(timestamp)

    assert len(readings) == len(simulator.devices)


def test_generate_readings_contains_correct_site_id():
    """All readings should use the simulator's site ID."""

    simulator = create_simulator()

    readings = simulator.generate_readings()

    for reading in readings:
        assert reading.site_id == "test_home_001"


def test_generate_readings_contains_correct_device_ids():
    """Generated readings should contain configured device IDs."""

    simulator = create_simulator()

    readings = simulator.generate_readings()

    generated_device_ids = {
        reading.device_id
        for reading in readings
    }

    expected_device_ids = {
        device.config.device_id
        for device in simulator.devices
    }

    assert generated_device_ids == expected_device_ids


def test_generate_readings_uses_provided_timestamp():
    """The provided timestamp should be used for all readings."""

    simulator = create_simulator()

    timestamp = datetime(
        2026,
        11,
        29,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    readings = simulator.generate_readings(timestamp)

    for reading in readings:
        assert reading.timestamp == timestamp


def test_generate_readings_rejects_naive_timestamp():
    """A timestamp without timezone information should be rejected."""

    simulator = create_simulator()

    naive_timestamp = datetime(
        2026,
        11,
        29,
        12,
        0,
        0,
    )

    with pytest.raises(
        ValueError,
        match="timestamp must be timezone-aware",
    ):
        simulator.generate_readings(naive_timestamp)


# --------------------------------------------------
# Electrical Calculation Tests
# --------------------------------------------------


def test_current_calculation_is_correct():
    """Current should be calculated using power, voltage and power factor."""

    simulator = create_simulator()

    readings = simulator.generate_readings()

    for reading in readings:
        expected_current = reading.power_w / (
            reading.voltage_v * reading.power_factor
        )

        assert reading.current_a == pytest.approx(
            expected_current,
            abs=0.01,
        )


def test_energy_calculation_is_correct():
    """Energy should be calculated using power and interval."""

    interval_seconds = 5.0

    simulator = create_simulator(
        interval_seconds=interval_seconds,
    )

    readings = simulator.generate_readings()

    for reading in readings:
        expected_energy = (
            reading.power_w * interval_seconds / 3600
        )

        assert reading.energy_wh == pytest.approx(
            expected_energy,
            abs=0.001,
        )


def test_total_power_calculation():
    """Total power should equal the sum of device power readings."""

    simulator = create_simulator()

    readings = simulator.generate_readings()

    expected_total = sum(
        reading.power_w
        for reading in readings
    )

    assert simulator.total_power(readings) == pytest.approx(
        expected_total,
        abs=0.01,
    )


def test_total_energy_calculation():
    """Total energy should equal the sum of device energy readings."""

    simulator = create_simulator()

    readings = simulator.generate_readings()

    expected_total = sum(
        reading.energy_wh
        for reading in readings
    )

    assert simulator.total_energy(readings) == pytest.approx(
        expected_total,
        abs=0.0001,
    )