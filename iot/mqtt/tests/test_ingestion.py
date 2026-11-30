"""Tests for MQTT ingestion service."""

import json
from unittest.mock import MagicMock

import pytest

from iot.mqtt.config import MQTTConfig
from iot.mqtt.ingestion import MQTTIngestionService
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


def create_message(topic, payload):
    """Create a mock MQTT message."""
    message = MagicMock()
    message.topic = topic
    message.payload = json.dumps(payload).encode("utf-8")
    return message


def create_reading():
    """Create a valid telemetry reading for testing."""
    return validate_telemetry_message(
        topic=VALID_TOPIC,
        payload_text=json.dumps(VALID_PAYLOAD),
        config=MQTTConfig(),
    )


def test_ingestion_service_initialization():
    service = MQTTIngestionService()

    assert service.is_connected is False
    assert service.received_messages == 0
    assert service.valid_messages == 0
    assert service.invalid_messages == 0
    assert service.stored_messages == 0
    assert service.storage_failed_messages == 0
    assert service.storage_enabled is False


def test_ingestion_service_accepts_custom_config():
    config = MQTTConfig(
        broker_host="192.168.1.10",
        broker_port=1884,
    )

    service = MQTTIngestionService(config)

    assert service.config.broker_host == "192.168.1.10"
    assert service.config.broker_port == 1884


def test_ingestion_service_accepts_repository():
    repository = MagicMock()

    service = MQTTIngestionService(
        repository=repository,
    )

    assert service.repository is repository
    assert service.storage_enabled is True


def test_on_connect_subscribes_to_telemetry():
    service = MQTTIngestionService()

    mock_client = MagicMock()

    service._on_connect(
        mock_client,
        None,
        None,
        0,
        None,
    )

    assert service.is_connected is True

    mock_client.subscribe.assert_called_once_with(
        "energysense/+/+/telemetry",
        qos=1,
    )


def test_on_connect_handles_failure():
    service = MQTTIngestionService()

    mock_client = MagicMock()

    service._on_connect(
        mock_client,
        None,
        None,
        1,
        None,
    )

    assert service.is_connected is False
    mock_client.subscribe.assert_not_called()


def test_valid_message_is_processed():
    service = MQTTIngestionService()

    message = create_message(
        VALID_TOPIC,
        VALID_PAYLOAD,
    )

    service.process_reading = MagicMock()

    service._on_message(
        service.client,
        None,
        message,
    )

    assert service.received_messages == 1
    assert service.valid_messages == 1
    assert service.invalid_messages == 0

    service.process_reading.assert_called_once()


def test_valid_message_is_stored_in_repository():
    repository = MagicMock()

    service = MQTTIngestionService(
        repository=repository,
    )

    message = create_message(
        VALID_TOPIC,
        VALID_PAYLOAD,
    )

    service._on_message(
        service.client,
        None,
        message,
    )

    repository.write_reading.assert_called_once()

    stored_reading = (
        repository.write_reading.call_args.kwargs["reading"]
    )

    assert stored_reading.device_id == "hvac_001"
    assert stored_reading.power_w == 1500.0

    assert service.received_messages == 1
    assert service.valid_messages == 1
    assert service.invalid_messages == 0
    assert service.stored_messages == 1
    assert service.storage_failed_messages == 0


def test_database_storage_failure_is_counted():
    repository = MagicMock()

    repository.write_reading.side_effect = RuntimeError(
        "Database unavailable"
    )

    service = MQTTIngestionService(
        repository=repository,
    )

    message = create_message(
        VALID_TOPIC,
        VALID_PAYLOAD,
    )

    # The database failure must not crash MQTT message processing.
    service._on_message(
        service.client,
        None,
        message,
    )

    assert service.received_messages == 1
    assert service.valid_messages == 1
    assert service.invalid_messages == 0

    assert service.stored_messages == 0
    assert service.storage_failed_messages == 1


def test_storage_disabled_when_repository_is_missing():
    service = MQTTIngestionService()

    reading = create_reading()

    service.process_reading(reading)

    assert service.storage_enabled is False
    assert service.stored_messages == 0
    assert service.storage_failed_messages == 0


def test_invalid_message_is_counted():
    service = MQTTIngestionService()

    message = create_message(
        VALID_TOPIC,
        {"invalid": "payload"},
    )

    service.process_reading = MagicMock()

    service._on_message(
        service.client,
        None,
        message,
    )

    assert service.received_messages == 1
    assert service.valid_messages == 0
    assert service.invalid_messages == 1

    service.process_reading.assert_not_called()


def test_invalid_json_is_counted():
    service = MQTTIngestionService()

    message = MagicMock()
    message.topic = VALID_TOPIC
    message.payload = b'{"power_w":'

    service._on_message(
        service.client,
        None,
        message,
    )

    assert service.received_messages == 1
    assert service.valid_messages == 0
    assert service.invalid_messages == 1


def test_multiple_messages_update_statistics():
    service = MQTTIngestionService()

    valid_message = create_message(
        VALID_TOPIC,
        VALID_PAYLOAD,
    )

    invalid_message = create_message(
        VALID_TOPIC,
        {"invalid": "payload"},
    )

    service._on_message(
        service.client,
        None,
        valid_message,
    )

    service._on_message(
        service.client,
        None,
        invalid_message,
    )

    service._on_message(
        service.client,
        None,
        valid_message,
    )

    assert service.received_messages == 3
    assert service.valid_messages == 2
    assert service.invalid_messages == 1


def test_disconnect_resets_connection_state():
    service = MQTTIngestionService()

    service._connected = True
    service._connection_event.set()

    service.disconnect()

    assert service.is_connected is False
    assert service._connection_event.is_set() is False


def test_process_reading_does_not_crash():
    service = MQTTIngestionService()

    message = create_message(
        VALID_TOPIC,
        VALID_PAYLOAD,
    )

    service._on_message(
        service.client,
        None,
        message,
    )

    assert service.valid_messages == 1