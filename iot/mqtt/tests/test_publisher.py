"""Tests for the MQTT publisher."""

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
import paho.mqtt.client as mqtt

from iot.mqtt.config import MQTTConfig
from iot.mqtt.publisher import MQTTPublisher
from iot.simulator.models import TelemetryReading


def create_reading():
    """Create a sample telemetry reading for tests."""

    return TelemetryReading(
        schema_version="1.0",
        site_id="home_001",
        device_id="hvac_001",
        timestamp=datetime.now(timezone.utc),
        power_w=1500.0,
        voltage_v=230.0,
        current_a=6.88,
        energy_wh=2.083,
        frequency_hz=50.0,
        power_factor=0.95,
    )


def test_publisher_initializes_with_default_config():
    publisher = MQTTPublisher()

    assert isinstance(publisher.config, MQTTConfig)
    assert publisher.config.broker_host == "127.0.0.1"
    assert publisher.is_connected is False


def test_publisher_accepts_custom_config():
    config = MQTTConfig(
        broker_host="localhost",
        broker_port=1884,
        qos=0,
    )

    publisher = MQTTPublisher(config=config)

    assert publisher.config == config


def test_connect_success(monkeypatch):
    """Test successful connection to the broker."""

    class FakeClient:
        def __init__(self, **kwargs):
            self.on_connect = None
            self.on_disconnect = None

        def connect(self, host, port, keepalive):
            assert host == "127.0.0.1"
            assert port == 1883
            assert keepalive == 60

        def loop_start(self):
            if self.on_connect:
                self.on_connect(
                    self,
                    None,
                    {},
                    0,
                    None,
                )

        def loop_stop(self):
            pass

        def disconnect(self):
            pass

    monkeypatch.setattr(mqtt, "Client", FakeClient)

    publisher = MQTTPublisher()

    assert publisher.connect() is True
    assert publisher.is_connected is True


def test_connect_timeout(monkeypatch):
    """Test connection timeout when broker does not respond."""

    class FakeClient:
        def __init__(self, **kwargs):
            self.on_connect = None
            self.on_disconnect = None

        def connect(self, host, port, keepalive):
            pass

        def loop_start(self):
            pass

        def loop_stop(self):
            pass

        def disconnect(self):
            pass

    monkeypatch.setattr(mqtt, "Client", FakeClient)

    publisher = MQTTPublisher()

    assert publisher.connect(timeout=0.01) is False
    assert publisher.is_connected is False


def test_publish_reading_success():
    """Test publishing telemetry successfully."""

    publisher = MQTTPublisher()
    publisher._connected = True

    published_data = {}

    class FakePublishResult:
        rc = mqtt.MQTT_ERR_SUCCESS

        def wait_for_publish(self, timeout=None):
            pass

        def is_published(self):
            return True

    def fake_publish(topic, payload, qos):
        published_data["topic"] = topic
        published_data["payload"] = payload
        published_data["qos"] = qos

        return FakePublishResult()

    publisher.client.publish = fake_publish

    reading = create_reading()

    result = publisher.publish_reading(reading)

    assert result is True
    assert published_data["topic"] == (
        "energysense/home_001/hvac_001/telemetry"
    )
    assert published_data["qos"] == 1
    assert "1500.0" in published_data["payload"]


def test_publish_reading_when_disconnected():
    """Publishing should fail when the publisher is disconnected."""

    publisher = MQTTPublisher()
    reading = create_reading()

    with pytest.raises(RuntimeError, match="not connected"):
        publisher.publish_reading(reading)


def test_publish_failure():
    """Test handling of an MQTT publish failure."""

    publisher = MQTTPublisher()
    publisher._connected = True

    class FakePublishResult:
        rc = 1

        def wait_for_publish(self, timeout=None):
            pass

        def is_published(self):
            return False

    publisher.client.publish = lambda *args, **kwargs: FakePublishResult()

    reading = create_reading()

    with pytest.raises(RuntimeError, match="Failed to publish"):
        publisher.publish_reading(reading)


def test_disconnect():
    """Test clean disconnection."""

    publisher = MQTTPublisher()
    publisher._connected = True

    publisher.disconnect()

    assert publisher.is_connected is False
