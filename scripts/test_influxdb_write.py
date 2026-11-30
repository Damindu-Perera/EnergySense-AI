"""
Real InfluxDB write and query integration test.

This script:
1. Loads local .env configuration.
2. Creates a unique test telemetry reading.
3. Writes the reading to InfluxDB.
4. Queries InfluxDB to verify the data was stored.
5. Never prints credentials.
"""

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from influxdb_client import InfluxDBClient

from backend.app.repositories.influxdb_repository import InfluxDBRepository
from iot.simulator.models import TelemetryReading


def load_env_file() -> dict[str, str]:
    """Read KEY=VALUE entries from the project's .env file."""

    env_path = Path(".env")

    if not env_path.exists():
        raise FileNotFoundError(".env file was not found")

    values: dict[str, str] = {}

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()

    return values


def main() -> None:
    config = load_env_file()

    url = config["INFLUXDB_URL"]
    token = config["INFLUXDB_TOKEN"]
    org = config["INFLUXDB_ORG"]
    bucket = config["INFLUXDB_BUCKET"]

    # Generate a unique device ID so this test does not overwrite
    # or interfere with normal simulated devices.
    test_device_id = f"influx_test_{uuid4().hex[:8]}"

    test_reading = TelemetryReading(
        schema_version=1,
        site_id="integration_test",
        device_id=test_device_id,
        timestamp=datetime.now(timezone.utc),
        power_w=123.45,
        voltage_v=230.0,
        current_a=0.5367,
        energy_wh=0.1715,
        frequency_hz=50.0,
        power_factor=0.99,
    )

    repository = InfluxDBRepository(
        url=url,
        token=token,
        org=org,
        bucket=bucket,
    )

    query_client = InfluxDBClient(
        url=url,
        token=token,
        org=org,
    )

    try:
        print("Writing test telemetry to InfluxDB...")

        repository.write_reading(
            reading=test_reading,
            device_type="integration_test",
        )

        print("Telemetry write completed.")

        flux_query = f'''
        from(bucket: "{bucket}")
            |> range(start: -5m)
            |> filter(fn: (r) => r._measurement == "energy_telemetry")
            |> filter(fn: (r) => r.device_id == "{test_device_id}")
        '''

        print("Querying InfluxDB for the test reading...")

        result = query_client.query_api().query(
            query=flux_query,
            org=org,
        )

        records = [
            record
            for table in result
            for record in table.records
        ]

        print(f"Records retrieved: {len(records)}")

        power_record_found = any(
            record.values.get("_field") == "power_w"
            and record.get_value() == 123.45
            for record in records
        )

        if power_record_found:
            print("\nSUCCESS!")
            print("Telemetry was written and retrieved successfully.")
            print(f"Test device ID: {test_device_id}")
            print("Verified power value: 123.45 W")
        else:
            print("\nFAILED!")
            print("The expected power value was not found.")

            for record in records:
                print(
                    f"Field: {record.values.get('_field')} | "
                    f"Value: {record.get_value()}"
                )

    finally:
        repository.close()
        query_client.close()


if __name__ == "__main__":
    main()
