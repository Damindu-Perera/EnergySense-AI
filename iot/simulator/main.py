"""Continuous EnergySense AI telemetry simulator with MQTT publishing."""

import time
from datetime import datetime, timezone

from .config import (
    DEVICE_CONFIGS,
    FREQUENCY_HZ,
    SITE_ID,
    SIMULATION_INTERVAL_SECONDS,
    VOLTAGE_V,
)
from .devices import SimulatedDevice
from .generator import EnergySimulator
from iot.mqtt.config import MQTTConfig
from iot.mqtt.publisher import MQTTPublisher


def create_simulator() -> EnergySimulator:
    """Create the simulator using the project configuration."""

    devices = [
        SimulatedDevice(config)
        for config in DEVICE_CONFIGS
    ]

    return EnergySimulator(
        devices=devices,
        site_id=SITE_ID,
        voltage_v=VOLTAGE_V,
        frequency_hz=FREQUENCY_HZ,
        interval_seconds=SIMULATION_INTERVAL_SECONDS,
    )


def print_readings(readings, simulator) -> None:
    """Print a readable summary of a simulation cycle."""

    timestamp = readings[0].timestamp

    print("\n" + "=" * 78)
    print(
        f"ENERGYSENSE AI | "
        f"{timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}"
    )
    print("=" * 78)

    print(
        f"{'DEVICE':<20}"
        f"{'POWER':>12}"
        f"{'VOLTAGE':>12}"
        f"{'CURRENT':>12}"
        f"{'ENERGY':>12}"
    )

    print("-" * 78)

    for reading in readings:
        device_config = next(
            config
            for config in DEVICE_CONFIGS
            if config.device_id == reading.device_id
        )

        print(
            f"{device_config.name:<20}"
            f"{reading.power_w:>10.2f} W"
            f"{reading.voltage_v:>10.1f} V"
            f"{reading.current_a:>10.3f} A"
            f"{reading.energy_wh:>10.4f} Wh"
        )

    print("-" * 78)

    total_power = simulator.total_power(readings)
    total_energy = simulator.total_energy(readings)

    print(f"TOTAL POWER:  {total_power:.2f} W")
    print(f"TOTAL ENERGY: {total_energy:.4f} Wh")
    print("=" * 78)


def publish_readings(
    readings,
    publisher: MQTTPublisher,
    mqtt_config: MQTTConfig,
) -> int:
    """Publish all readings and return the number of successful publications."""

    successful_publications = 0

    print("\nMQTT PUBLICATION")

    for reading in readings:
        topic = mqtt_config.device_telemetry_topic(
            reading.site_id,
            reading.device_id,
        )

        try:
            publisher.publish_reading(reading)

            successful_publications += 1

            print(f"[OK] {reading.device_id} -> {topic}")

        except Exception as error:
            print(
                f"[ERROR] Failed to publish "
                f"{reading.device_id}: {error}"
            )

    print(
        f"Published successfully: "
        f"{successful_publications}/{len(readings)} devices"
    )

    return successful_publications


def main() -> None:
    """Run the energy simulator and MQTT publisher continuously."""

    simulator = create_simulator()

    mqtt_config = MQTTConfig()
    publisher = MQTTPublisher(mqtt_config)

    print("\n" + "=" * 78)
    print("ENERGYSENSE AI - CONTINUOUS MQTT TELEMETRY")
    print("=" * 78)
    print(f"Site ID: {SITE_ID}")
    print(f"Devices: {len(DEVICE_CONFIGS)}")
    print(f"MQTT Broker: {mqtt_config.broker_host}:{mqtt_config.broker_port}")
    print(f"Simulation interval: {SIMULATION_INTERVAL_SECONDS} seconds")
    print("=" * 78)

    print("\nConnecting to MQTT broker...")

    if not publisher.connect():
        print("\nERROR: Could not connect to MQTT broker.")
        print("Please ensure Mosquitto is running.")
        return

    print("MQTT connection established successfully!")
    print("\nStarting continuous telemetry publishing...")
    print("Press Ctrl+C to stop.\n")

    cycle_number = 0

    try:
        while True:
            cycle_number += 1

            timestamp = datetime.now(timezone.utc)

            readings = simulator.generate_readings(timestamp)

            print_readings(readings, simulator)

            print(f"\nCYCLE #{cycle_number}")

            publish_readings(
                readings=readings,
                publisher=publisher,
                mqtt_config=mqtt_config,
            )

            time.sleep(SIMULATION_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\n\nShutdown requested by user.")

    finally:
        publisher.disconnect()

        print("MQTT publisher disconnected.")
        print("EnergySense AI telemetry pipeline stopped.")
        print("Shutdown completed successfully.")


if __name__ == "__main__":
    main()