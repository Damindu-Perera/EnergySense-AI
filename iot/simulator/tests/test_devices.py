import random
from datetime import datetime, timezone

from iot.simulator.devices import SimulatedDevice
from iot.simulator.models import DeviceConfig


def create_device(
    device_type: str,
    rated_power_w: float,
    seed: int = 42,
) -> SimulatedDevice:
    """Create a deterministic simulated device for testing."""

    config = DeviceConfig(
        device_id=f"{device_type}_001",
        name=f"Test {device_type}",
        device_type=device_type,
        location="Test Location",
        rated_power_w=rated_power_w,
    )

    return SimulatedDevice(
        config=config,
        rng=random.Random(seed),
    )


# --------------------------------------------------
# HVAC Tests
# --------------------------------------------------


def test_hvac_power_is_within_valid_range():
    """HVAC power should never exceed its rated power."""

    device = create_device("hvac", rated_power_w=3500)

    timestamp = datetime.now(timezone.utc)

    for _ in range(100):
        power = device.generate_power(timestamp)

        assert 0 <= power <= 3500


# --------------------------------------------------
# Water Heater Tests
# --------------------------------------------------


def test_water_heater_power_is_within_valid_range():
    """Water heater power should never exceed rated power."""

    device = create_device("water_heater", rated_power_w=2000)

    timestamp = datetime.now(timezone.utc)

    for _ in range(100):
        power = device.generate_power(timestamp)

        assert 0 <= power <= 2000


# --------------------------------------------------
# Refrigerator Tests
# --------------------------------------------------


def test_refrigerator_power_is_within_valid_range():
    """Refrigerator power should never exceed rated power."""

    device = create_device("refrigerator", rated_power_w=200)

    timestamp = datetime.now(timezone.utc)

    for _ in range(100):
        power = device.generate_power(timestamp)

        assert 0 <= power <= 200


# --------------------------------------------------
# Lighting Tests
# --------------------------------------------------


def test_lighting_power_during_day():
    """Lighting should generally use low power during daytime."""

    device = create_device("lighting", rated_power_w=500)

    daytime = datetime(
        2026,
        11,
        29,
        12,
        0,
        0,
        tzinfo=timezone.utc,
    )

    for _ in range(100):
        power = device.generate_power(daytime)

        assert 0 <= power <= 500


def test_lighting_power_during_night():
    """Lighting power during nighttime should remain within rated power."""

    device = create_device("lighting", rated_power_w=500)

    nighttime = datetime(
        2026,
        11,
        29,
        23,
        0,
        0,
        tzinfo=timezone.utc,
    )

    for _ in range(100):
        power = device.generate_power(nighttime)

        assert 0 <= power <= 500


# --------------------------------------------------
# Washing Machine Tests
# --------------------------------------------------


def test_washing_machine_power_is_within_valid_range():
    """Washing machine power should never exceed rated power."""

    device = create_device("washing_machine", rated_power_w=2200)

    timestamp = datetime.now(timezone.utc)

    for _ in range(1000):
        power = device.generate_power(timestamp)

        assert 0 <= power <= 2200


# --------------------------------------------------
# Unknown Device Tests
# --------------------------------------------------


def test_unknown_device_generates_standby_power():
    """Unknown device types should generate low standby consumption."""

    device = create_device("unknown_device", rated_power_w=100)

    timestamp = datetime.now(timezone.utc)

    for _ in range(100):
        power = device.generate_power(timestamp)

        assert 1 <= power <= 5