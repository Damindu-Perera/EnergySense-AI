"""Validation for incoming EnergySense AI MQTT telemetry."""

import json
import math
from datetime import datetime

from iot.mqtt.config import MQTTConfig
from iot.simulator.models import TelemetryReading


REQUIRED_FIELDS = {
    "schema_version",
    "site_id",
    "device_id",
    "timestamp",
    "power_w",
    "voltage_v",
    "current_a",
    "energy_wh",
    "frequency_hz",
    "power_factor",
}


def _validate_numeric_field(
    payload: dict,
    field_name: str,
) -> float:
    """Validate and return a numeric telemetry field."""

    value = payload.get(field_name)

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a number")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be finite")

    return value


def _validate_metadata_field(
    payload: dict,
    field_name: str,
) -> str:
    """Validate and return a telemetry metadata field."""

    value = payload.get(field_name, "UNKNOWN")

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")

    if not value.strip():
        raise ValueError(f"{field_name} cannot be empty")

    return value


def validate_telemetry_message(
    topic: str,
    payload_text: str,
    config: MQTTConfig | None = None,
) -> TelemetryReading:
    """
    Validate an MQTT telemetry topic and payload.

    Returns:
        A validated TelemetryReading.

    Raises:
        ValueError: If the topic or payload is invalid.
    """

    config = config or MQTTConfig()

    # --------------------------------------------------
    # 1. Validate MQTT topic structure
    # --------------------------------------------------

    topic_parts = topic.split("/")

    if len(topic_parts) != 4:
        raise ValueError("Invalid telemetry topic structure")

    topic_prefix, topic_site_id, topic_device_id, topic_type = topic_parts

    if topic_prefix != config.topic_prefix:
        raise ValueError("Invalid MQTT topic prefix")

    if topic_type != "telemetry":
        raise ValueError("Topic is not a telemetry topic")

    if not topic_site_id or not topic_device_id:
        raise ValueError("Site ID and device ID cannot be empty")

    # --------------------------------------------------
    # 2. Parse JSON payload
    # --------------------------------------------------

    try:
        payload = json.loads(payload_text)

    except json.JSONDecodeError as error:
        raise ValueError("Payload is not valid JSON") from error

    if not isinstance(payload, dict):
        raise ValueError("Telemetry payload must be a JSON object")

    # --------------------------------------------------
    # 3. Validate required fields
    # --------------------------------------------------

    missing_fields = REQUIRED_FIELDS - payload.keys()

    if missing_fields:
        missing = ", ".join(sorted(missing_fields))
        raise ValueError(f"Missing required fields: {missing}")

    # --------------------------------------------------
    # 4. Validate identity against MQTT topic
    # --------------------------------------------------

    if payload["site_id"] != topic_site_id:
        raise ValueError("Payload site_id does not match MQTT topic")

    if payload["device_id"] != topic_device_id:
        raise ValueError("Payload device_id does not match MQTT topic")

    if not isinstance(payload["schema_version"], str):
        raise ValueError("schema_version must be a string")

    if not payload["schema_version"].strip():
        raise ValueError("schema_version cannot be empty")

    # --------------------------------------------------
    # 5. Validate timestamp
    # --------------------------------------------------

    timestamp_value = payload["timestamp"]

    if not isinstance(timestamp_value, str):
        raise ValueError("timestamp must be a string")

    try:
        timestamp = datetime.fromisoformat(
            timestamp_value.replace("Z", "+00:00")
        )

    except ValueError as error:
        raise ValueError("timestamp must be valid ISO 8601") from error

    if timestamp.tzinfo is None:
        raise ValueError("timestamp must be timezone-aware")

    # --------------------------------------------------
    # 6. Validate numeric telemetry fields
    # --------------------------------------------------

    power_w = _validate_numeric_field(payload, "power_w")
    voltage_v = _validate_numeric_field(payload, "voltage_v")
    current_a = _validate_numeric_field(payload, "current_a")
    energy_wh = _validate_numeric_field(payload, "energy_wh")
    frequency_hz = _validate_numeric_field(payload, "frequency_hz")
    power_factor = _validate_numeric_field(payload, "power_factor")

    if power_w < 0:
        raise ValueError("power_w cannot be negative")

    if voltage_v <= 0:
        raise ValueError("voltage_v must be greater than zero")

    if current_a < 0:
        raise ValueError("current_a cannot be negative")

    if energy_wh < 0:
        raise ValueError("energy_wh cannot be negative")

    if frequency_hz <= 0:
        raise ValueError("frequency_hz must be greater than zero")

    if not 0 < power_factor <= 1:
        raise ValueError("power_factor must be between 0 and 1")

    # --------------------------------------------------
    # 7. Validate device metadata
    # --------------------------------------------------

    state = _validate_metadata_field(payload, "state")
    operating_mode = _validate_metadata_field(payload, "operating_mode")

    # --------------------------------------------------
    # 8. Create validated telemetry model
    # --------------------------------------------------

    return TelemetryReading(
        schema_version=payload["schema_version"],
        site_id=payload["site_id"],
        device_id=payload["device_id"],
        timestamp=timestamp,
        power_w=power_w,
        voltage_v=voltage_v,
        current_a=current_a,
        energy_wh=energy_wh,
        frequency_hz=frequency_hz,
        power_factor=power_factor,
        state=state,
        operating_mode=operating_mode,
    )