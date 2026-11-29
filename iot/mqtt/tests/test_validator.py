"""Tests for MQTT telemetry validation."""

import json
from copy import deepcopy

import pytest

from iot.mqtt.validator import validate_telemetry_message

VALID_TOPIC = "energysense/home_001/hvac_001/telemetry"

VALID_PAYLOAD = {
    "schema_version": "1.0",
    "site_id": "home_001",
    "device_id": "hvac_001",
    "timestamp": "2026-11-29T16:00:00+00:00",
    "power_w": 1500.0,
    "voltage_v": 230.0,
    "current_a": 6.865,
    "energy_wh": 2.0833,
    "frequency_hz": 50.0,
    "power_factor": 0.95,
}

def payload_json(payload=None):
    """Convert a payload dictionary into JSON."""

    return json.dumps(payload or VALID_PAYLOAD)

def test_valid_telemetry_is_accepted():
    reading = validate_telemetry_message(
        VALID_TOPIC,
        payload_json(),
    )

    assert reading.site_id == "home_001"
    assert reading.device_id == "hvac_001"
    assert reading.power_w == 1500.0
    assert reading.voltage_v == 230.0
    assert reading.power_factor == 0.95

def test_invalid_json_is_rejected():
    with pytest.raises(ValueError, match="valid JSON"):
        validate_telemetry_message(
            VALID_TOPIC,
            '{"power_w":',
        )

def test_non_object_json_is_rejected():
    with pytest.raises(ValueError, match="JSON object"):
        validate_telemetry_message(
            VALID_TOPIC,
            json.dumps([1, 2, 3]),
        )

def test_missing_required_field_is_rejected():
    payload = deepcopy(VALID_PAYLOAD)
    del payload["power_w"]

    with pytest.raises(ValueError, match="Missing required fields"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_invalid_topic_structure_is_rejected():
    with pytest.raises(ValueError, match="topic structure"):
        validate_telemetry_message(
            "energysense/home_001/telemetry",
            payload_json(),
        )

def test_wrong_topic_prefix_is_rejected():
    with pytest.raises(ValueError, match="topic prefix"):
        validate_telemetry_message(
            "wrongprefix/home_001/hvac_001/telemetry",
            payload_json(),
        )

def test_topic_and_payload_site_id_must_match():
    payload = deepcopy(VALID_PAYLOAD)
    payload["site_id"] = "another_site"

    with pytest.raises(ValueError, match="site_id does not match"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_topic_and_payload_device_id_must_match():
    payload = deepcopy(VALID_PAYLOAD)
    payload["device_id"] = "fridge_001"

    with pytest.raises(ValueError, match="device_id does not match"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_naive_timestamp_is_rejected():
    payload = deepcopy(VALID_PAYLOAD)
    payload["timestamp"] = "2026-11-29T16:00:00"

    with pytest.raises(ValueError, match="timezone-aware"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_negative_power_is_rejected():
    payload = deepcopy(VALID_PAYLOAD)
    payload["power_w"] = -100

    with pytest.raises(ValueError, match="cannot be negative"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_zero_voltage_is_rejected():
    payload = deepcopy(VALID_PAYLOAD)
    payload["voltage_v"] = 0

    with pytest.raises(ValueError, match="greater than zero"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_invalid_power_factor_is_rejected():
    payload = deepcopy(VALID_PAYLOAD)
    payload["power_factor"] = 1.5

    with pytest.raises(ValueError, match="between 0 and 1"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_boolean_is_not_accepted_as_numeric_value():
    payload = deepcopy(VALID_PAYLOAD)
    payload["power_w"] = True

    with pytest.raises(ValueError, match="must be a number"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )

def test_nan_power_is_rejected():
    payload = deepcopy(VALID_PAYLOAD)
    payload["power_w"] = float("nan")

    with pytest.raises(ValueError, match="finite"):
        validate_telemetry_message(
            VALID_TOPIC,
            payload_json(payload),
        )
