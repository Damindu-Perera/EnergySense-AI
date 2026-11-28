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


def create_simulator() -> EnergySimulator:
    """
    Create the simulator using the project configuration.
    """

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
    """
    Print a readable summary of a simulation cycle.
    """

    timestamp = readings[0].timestamp

    print("\n" + "=" * 78)
    print(f"ENERGYSENSE AI | {timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}")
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


def main() -> None:
    """
    Run the energy simulator continuously.
    """

    simulator = create_simulator()

    print("\nStarting EnergySense AI Energy Simulator...")
    print(f"Site ID: {SITE_ID}")
    print(f"Devices: {len(DEVICE_CONFIGS)}")
    print(
        f"Simulation interval: "
        f"{SIMULATION_INTERVAL_SECONDS} seconds"
    )
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            timestamp = datetime.now(timezone.utc)

            readings = simulator.generate_readings(timestamp)

            print_readings(readings, simulator)

            time.sleep(SIMULATION_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\n\nEnergySense AI Simulator stopped.")
        print("Shutdown completed successfully.")


if __name__ == "__main__":
    main()