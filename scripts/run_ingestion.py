"""Run the EnergySense AI MQTT ingestion service."""

import logging
import os
import time
from pathlib import Path

from backend.app.repositories.influxdb_repository import (
    InfluxDBRepository,
)
from iot.mqtt.ingestion import MQTTIngestionService


def load_env_file() -> None:
    """Load project .env values without overriding existing environment variables."""

    env_path = Path(".env")

    if not env_path.exists():
        return

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)

        key = key.strip()
        value = value.strip()

        if key and key not in os.environ:
            os.environ[key] = value


def create_influxdb_repository() -> InfluxDBRepository:
    """Create the InfluxDB repository using environment configuration."""

    return InfluxDBRepository(
        url=os.getenv("INFLUXDB_URL"),
        token=os.getenv("INFLUXDB_TOKEN"),
        org=os.getenv("INFLUXDB_ORG"),
        bucket=os.getenv("INFLUXDB_BUCKET"),
    )


def main() -> None:
    """Start and maintain the MQTT ingestion service."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    load_env_file()

    print("=" * 70)
    print("ENERGYSENSE AI - MQTT INGESTION SERVICE")
    print("=" * 70)

    print("\nInitializing InfluxDB...")

    try:
        repository = create_influxdb_repository()

    except Exception as error:
        print("\nERROR: Could not initialize InfluxDB.")
        print(f"Reason: {error}")
        print("Check your .env configuration.")
        return

    if not repository.health_check():
        print("\nERROR: InfluxDB is not reachable.")
        repository.close()
        return

    print("InfluxDB connection successful!")
    print(f"Database bucket: {repository.bucket}")

    service = MQTTIngestionService(
        repository=repository,
    )

    print("\nConnecting to MQTT broker...")

    if not service.connect():
        print("\nERROR: Could not connect to MQTT broker.")
        print("Ensure Mosquitto is running.")

        repository.close()
        return

    print("Connected successfully!")
    print(f"Subscribed to: {service.config.telemetry_topic}")
    print("Database storage: ENABLED")
    print("\nWaiting for telemetry messages...")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutdown requested.")

    finally:
        service.disconnect()
        repository.close()

        print("\n" + "=" * 70)
        print("INGESTION STATISTICS")
        print("=" * 70)
        print(f"Received messages:       {service.received_messages}")
        print(f"Valid messages:          {service.valid_messages}")
        print(f"Invalid messages:        {service.invalid_messages}")
        print(f"Stored messages:         {service.stored_messages}")
        print(f"Storage failures:        {service.storage_failed_messages}")
        print("=" * 70)
        print("Ingestion service stopped.")


if __name__ == "__main__":
    main()