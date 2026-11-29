"""MQTT configuration for EnergySense AI."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MQTTConfig:
    """Configuration settings for the MQTT connection."""

    broker_host: str = "127.0.0.1"
    broker_port: int = 1883
    keepalive: int = 60
    qos: int = 1

    topic_prefix: str = "energysense"

    @property
    def telemetry_topic(self) -> str:
        """Return the wildcard telemetry topic."""
        return f"{self.topic_prefix}/+/+/telemetry"

    def device_telemetry_topic(self, site_id: str, device_id: str) -> str:
        """Return the telemetry topic for a specific device."""
        return f"{self.topic_prefix}/{site_id}/{device_id}/telemetry"

    def device_status_topic(self, site_id: str, device_id: str) -> str:
        """Return the status topic for a specific device."""
        return f"{self.topic_prefix}/{site_id}/{device_id}/status"
