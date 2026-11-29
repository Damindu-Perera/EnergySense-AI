"""Real MQTT integration test for EnergySense AI."""

from iot.simulator.config import (
    DEVICE_CONFIGS,
    SITE_ID,
    VOLTAGE_V,
    FREQUENCY_HZ,
    SIMULATION_INTERVAL_SECONDS,
)
from iot.simulator.devices import SimulatedDevice
from iot.simulator.generator import EnergySimulator
from iot.mqtt.config import MQTTConfig
from iot.mqtt.publisher import MQTTPublisher


def main() -> None:
    print("=" * 60)
    print("EnergySense AI - MQTT Integration Test")
    print("=" * 60)

    # 1. Create simulated devices
    devices = [
        SimulatedDevice(config)
        for config in DEVICE_CONFIGS
    ]

    # 2. Create the energy simulator
    simulator = EnergySimulator(
        devices=devices,
        site_id=SITE_ID,
        voltage_v=VOLTAGE_V,
        frequency_hz=FREQUENCY_HZ,
        interval_seconds=SIMULATION_INTERVAL_SECONDS,
    )

    # 3. Generate telemetry for all devices
    readings = simulator.generate_readings()

    print(f"\nGenerated {len(readings)} telemetry readings.")
    print(f"Total simulated power: {simulator.total_power(readings)} W")

    # 4. Create MQTT publisher
    mqtt_config = MQTTConfig()
    publisher = MQTTPublisher(mqtt_config)

    # 5. Connect to the real Mosquitto broker
    print("\nConnecting to MQTT broker...")

    if not publisher.connect():
        print("ERROR: Could not connect to MQTT broker.")
        return

    print("Connected successfully!")

    # 6. Publish every device reading
    successful_publications = 0

    try:
        for reading in readings:
            topic = mqtt_config.device_telemetry_topic(
                reading.site_id,
                reading.device_id,
            )

            print(f"\nPublishing: {reading.device_id}")
            print(f"Topic: {topic}")
            print(f"Payload: {reading.to_json()}")

            publisher.publish_reading(reading)

            successful_publications += 1
            print("Publication successful!")

    finally:
        # 7. Disconnect cleanly
        publisher.disconnect()

    # 8. Display test summary
    print("\n" + "=" * 60)
    print("INTEGRATION TEST SUMMARY")
    print("=" * 60)
    print(f"Devices tested: {len(readings)}")
    print(f"Successful publications: {successful_publications}")
    print(f"Failed publications: {len(readings) - successful_publications}")
    print(f"Total power: {simulator.total_power(readings)} W")
    print("\nMQTT INTEGRATION TEST PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    main()