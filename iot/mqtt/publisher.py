"""MQTT publisher for EnergySense AI telemetry."""

import logging
import threading
from typing import Optional

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion, MQTTProtocolVersion

from iot.mqtt.config import MQTTConfig
from iot.simulator.models import TelemetryReading


logger = logging.getLogger(__name__)


class MQTTPublisher:
    """Publish energy telemetry readings to an MQTT broker."""

    def __init__(self, config: Optional[MQTTConfig] = None) -> None:
        self.config = config or MQTTConfig()

        self._connected = False
        self._connection_event = threading.Event()

        self.client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            protocol=MQTTProtocolVersion.MQTTv311,
        )

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

    @property
    def is_connected(self) -> bool:
        """Return the current connection status."""
        return self._connected

    def _on_connect(
        self,
        client: mqtt.Client,
        userdata,
        flags,
        reason_code,
        properties,
    ) -> None:
        """Handle the broker connection callback."""

        if reason_code == 0:
            self._connected = True
            self._connection_event.set()
            logger.info("Connected to MQTT broker")
        else:
            self._connected = False
            logger.error("MQTT connection failed: %s", reason_code)

    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata,
        disconnect_flags,
        reason_code,
        properties,
    ) -> None:
        """Handle the broker disconnection callback."""

        self._connected = False
        self._connection_event.clear()

        logger.warning(
            "Disconnected from MQTT broker. Reason: %s",
            reason_code,
        )

    def connect(self, timeout: float = 10.0) -> bool:
        """Connect to the MQTT broker and wait for connection confirmation."""

        if self._connected:
            logger.info("Already connected to MQTT broker")
            return True

        self._connection_event.clear()

        try:
            self.client.connect(
                self.config.broker_host,
                self.config.broker_port,
                self.config.keepalive,
            )

            self.client.loop_start()

            connected = self._connection_event.wait(timeout=timeout)

            if not connected:
                logger.error("MQTT connection timed out")
                self.client.loop_stop()
                return False

            return self._connected

        except Exception:
            logger.exception("Failed to connect to MQTT broker")
            return False

    def publish_reading(
        self,
        reading: TelemetryReading,
        timeout: float = 10.0,
    ) -> bool:
        """Publish one telemetry reading."""

        if not self._connected:
            raise RuntimeError("MQTT publisher is not connected")

        topic = self.config.device_telemetry_topic(
            reading.site_id,
            reading.device_id,
        )

        payload = reading.to_json()

        result = self.client.publish(
            topic,
            payload=payload,
            qos=self.config.qos,
        )

        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(
                f"Failed to publish MQTT message: {result.rc}"
            )

        result.wait_for_publish(timeout=timeout)

        if not result.is_published():
            raise TimeoutError(
                f"MQTT publish timed out for topic: {topic}"
            )

        logger.debug("Published telemetry to %s", topic)

        return True

    def disconnect(self) -> None:
        """Disconnect cleanly from the MQTT broker."""

        if self.client is not None:
            self.client.disconnect()
            self.client.loop_stop()

        self._connected = False
        self._connection_event.clear()

        logger.info("MQTT publisher disconnected")
