"""Tests for MQTT configuration."""

import pytest

from iot.mqtt.config import MQTTConfig


def test_default_configuration():
    config = MQTTConfig()

    assert config.broker_host == "127.0.0.1"
    assert config.broker_port == 1883
    assert config.keepalive == 60
    assert config.qos == 1
    assert config.topic_prefix == "energysense"


def test_telemetry_wildcard_topic():
    config = MQTTConfig()

    assert config.telemetry_topic == "energysense/+/+/telemetry"


def test_device_telemetry_topic():
    config = MQTTConfig()

    topic = config.device_telemetry_topic("home_001", "hvac_001")

    assert topic == "energysense/home_001/hvac_001/telemetry"


def test_device_status_topic():
    config = MQTTConfig()

    topic = config.device_status_topic("home_001", "hvac_001")

    assert topic == "energysense/home_001/hvac_001/status"


def test_configuration_is_immutable():
    config = MQTTConfig()

    with pytest.raises(AttributeError):
        config.broker_port = 9999
