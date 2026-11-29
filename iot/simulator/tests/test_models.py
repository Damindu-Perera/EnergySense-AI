import json
from datetime import datetime, timezone, timedelta

import pytest

from iot.simulator.models import DeviceConfig, TelemetryReading

# --------------------------------------------------
# DeviceConfig Tests
# --------------------------------------------------

def test_device_config_creation():
    """Test that a valid DeviceConfig can be created."""

    device = DeviceConfig(
        device_id="hvac_001",
        name="HVAC System",
        device_type="hvac",
        location="Living Room",
        rated_power_w=3500,
        power_factor=0.95,
    )

    assert device.device_id == "hvac_001"
    assert device.name == "HVAC System"
    assert device.device_type == "hvac"
    assert device.location == "Living Room"
    assert device.rated_power_w == 3500
    assert device.power_factor == 0.95

def test_device_config_rejects_empty_device_id():
    """Test that an empty device ID raises ValueError."""

    with pytest.raises(ValueError, match="device_id cannot be empty"):
        DeviceConfig(
            device_id="",
            name="Test Device",
            device_type="test",
            location="Test Location",
            rated_power_w=100,
        )

def test_device_config_rejects_invalid_rated_power():
    """Test that rated power must be greater than zero."""

    with pytest.raises(
        ValueError,
        match="rated_power_w must be greater than zero",
    ):
        DeviceConfig(
            device_id="device_001",
            name="Test Device",
            device_type="test",
            location="Test Location",
            rated_power_w=0,
        )

def test_device_config_rejects_invalid_power_factor():
    """Test that power factor must be between 0 and 1."""

    with pytest.raises(
        ValueError,
        match="power_factor must be between 0 and 1",
    ):
        DeviceConfig(
            device_id="device_001",
            name="Test Device",
            device_type="test",
            location="Test Location",
            rated_power_w=100,
            power_factor=1.5,
        )

# --------------------------------------------------
# TelemetryReading Tests
# --------------------------------------------------

def create_sample_reading():
    """Create a sample telemetry reading for testing."""

    return TelemetryReading(
        schema_version="1.0",
        site_id="home_001",
        device_id="hvac_001",
        timestamp=datetime(
            2026,
            11,
            29,
            12,
            0,
            0,
            tzinfo=timezone.utc,
        ),
        power_w=1500.0,
        voltage_v=230.0,
        current_a=6.865,
        energy_wh=2.0833,
        frequency_hz=50.0,
        power_factor=0.95,
    )

def test_telemetry_reading_creation():
    """Test that a valid telemetry reading can be created."""

    reading = create_sample_reading()

    assert reading.site_id == "home_001"
    assert reading.device_id == "hvac_001"
    assert reading.power_w == 1500.0
    assert reading.voltage_v == 230.0
    assert reading.frequency_hz == 50.0
    assert reading.power_factor == 0.95

def test_telemetry_reading_rejects_naive_timestamp():
    """Test that timestamps must include timezone information."""

    with pytest.raises(
        ValueError,
        match="timestamp must be timezone-aware",
    ):
        TelemetryReading(
            schema_version="1.0",
            site_id="home_001",
            device_id="hvac_001",
            timestamp=datetime(2026, 11, 29, 12, 0, 0),
            power_w=1500.0,
            voltage_v=230.0,
            current_a=6.865,
            energy_wh=2.0833,
            frequency_hz=50.0,
            power_factor=0.95,
        )

def test_telemetry_to_dict_converts_timestamp_to_utc():
    """Test that timestamps are serialized in UTC."""

    timestamp = datetime(
        2026,
        11,
        29,
        14,
        0,
        0,
        tzinfo=timezone(timedelta(hours=2)),
    )

    reading = create_sample_reading()
    reading.timestamp = timestamp

    result = reading.to_dict()

    assert result["timestamp"] == "2026-11-29T12:00:00+00:00"

def test_telemetry_to_json_is_valid_json():
    """Test that telemetry can be converted into valid JSON."""

    reading = create_sample_reading()

    json_output = reading.to_json()
    parsed_json = json.loads(json_output)

    assert parsed_json["site_id"] == "home_001"
    assert parsed_json["device_id"] == "hvac_001"
    assert parsed_json["power_w"] == 1500.0
    assert parsed_json["voltage_v"] == 230.0