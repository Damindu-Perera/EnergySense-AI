"""Run the EnergySense AI MQTT ingestion service."""

import logging
import time

from iot.mqtt.ingestion import MQTTIngestionService


def main() -> None:
    """Start and maintain the MQTT ingestion service."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    service = MQTTIngestionService()

    print("=" * 70)
    print("ENERGYSENSE AI - MQTT INGESTION SERVICE")
    print("=" * 70)

    print("\nConnecting to MQTT broker...")

    if not service.connect():
        print("\nERROR: Could not connect to MQTT broker.")
        print("Ensure Mosquitto is running.")
        return

    print("Connected successfully!")
    print(f"Subscribed to: {service.config.telemetry_topic}")
    print("\nWaiting for telemetry messages...")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nShutdown requested.")

    finally:
        service.disconnect()

        print("\n" + "=" * 70)
        print("INGESTION STATISTICS")
        print("=" * 70)
        print(f"Received messages: {service.received_messages}")
        print(f"Valid messages:    {service.valid_messages}")
        print(f"Invalid messages: {service.invalid_messages}")
        print("=" * 70)
        print("Ingestion service stopped.")


if __name__ == "__main__":
    main()