"""MQTT ingestion service for EnergySense AI."""

import logging
import threading
from typing import Optional

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion, MQTTProtocolVersion

from iot.mqtt.config import MQTTConfig
from iot.mqtt.validator import validate_telemetry_message


logger = logging.getLogger(__name__)


class MQTTIngestionService:
    """Receive, validate, and process MQTT telemetry messages."""

    def __init__(self, config: Optional[MQTTConfig] = None) -> None:
        self.config = config or MQTTConfig()

        self._connected = False
        self._connection_event = threading.Event()

        self.received_messages = 0
        self.valid_messages = 0
        self.invalid_messages = 0

        self.client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            protocol=MQTTProtocolVersion.MQTTv311,
        )

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message

    @property
    def is_connected(self) -> bool:
        """Return whether the ingestion service is connected."""
        return self._connected

    def _on_connect(
        self,
        client: mqtt.Client,
        userdata,
        flags,
        reason_code,
        properties,
    ) -> None:
        """Subscribe to telemetry after connecting."""

        if reason_code == 0:
            self._connected = True
            self._connection_event.set()

            topic = self.config.telemetry_topic

            client.subscribe(topic, qos=self.config.qos)

            logger.info(
                "Connected to MQTT broker. Subscribed to: %s",
                topic,
            )

        else:
            self._connected = False

            logger.error(
                "MQTT ingestion connection failed: %s",
                reason_code,
            )

    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata,
        disconnect_flags,
        reason_code,
        properties,
    ) -> None:
        """Handle broker disconnection."""

        self._connected = False
        self._connection_event.clear()

        logger.warning(
            "MQTT ingestion disconnected. Reason: %s",
            reason_code,
        )

    def _on_message(
        self,
        client: mqtt.Client,
        userdata,
        message: mqtt.MQTTMessage,
    ) -> None:
        """Receive and validate telemetry messages."""

        self.received_messages += 1

        topic = message.topic
        payload_text = message.payload.decode("utf-8", errors="replace")

        logger.info("Received telemetry message: %s", topic)

        try:
            reading = validate_telemetry_message(
                topic=topic,
                payload_text=payload_text,
                config=self.config,
            )

            self.valid_messages += 1

            logger.info(
                "VALID TELEMETRY | Device: %s | Power: %.2f W | "
                "Voltage: %.2f V | Energy: %.4f Wh",
                reading.device_id,
                reading.power_w,
                reading.voltage_v,
                reading.energy_wh,
            )

            self.process_reading(reading)

        except ValueError as error:
            self.invalid_messages += 1

            logger.warning(
                "INVALID TELEMETRY | Topic: %s | Error: %s",
                topic,
                error,
            )

    def process_reading(self, reading) -> None:
        """Process validated telemetry.

        This method will later store readings in InfluxDB.
        """

        logger.debug(
            "Validated reading ready for storage: %s",
            reading.device_id,
        )

    def connect(self, timeout: float = 10.0) -> bool:
        """Connect to MQTT and wait for connection confirmation."""

        if self._connected:
            logger.info("Ingestion service is already connected")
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
                logger.error("MQTT ingestion connection timed out")
                self.client.loop_stop()
                return False

            return self._connected

        except Exception:
            logger.exception("Failed to connect MQTT ingestion service")
            return False

    def run(self) -> None:
        """Keep the MQTT ingestion service running."""

        logger.info("Starting MQTT ingestion service")

        try:
            self.client.loop_forever()

        except KeyboardInterrupt:
            logger.info("Shutdown requested")

        finally:
            self.disconnect()

    def disconnect(self) -> None:
        """Disconnect the ingestion service cleanly."""

        if self.client is not None:
            self.client.disconnect()
            self.client.loop_stop()

        self._connected = False
        self._connection_event.clear()

        logger.info("MQTT ingestion service disconnected")

        logger.info(
            "Statistics | Received: %d | Valid: %d | Invalid: %d",
            self.received_messages,
            self.valid_messages,
            self.invalid_messages,
        )