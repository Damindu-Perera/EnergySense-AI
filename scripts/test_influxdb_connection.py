"""
Real InfluxDB connection test for EnergySense AI.

Loads configuration from the local .env file without printing secrets.
"""

from pathlib import Path

from backend.app.repositories.influxdb_repository import InfluxDBRepository


def load_env_file() -> dict[str, str]:
    """Read simple KEY=VALUE entries from the project .env file."""

    env_path = Path(".env")
    values: dict[str, str] = {}

    if not env_path.exists():
        raise FileNotFoundError(".env file was not found")

    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        values[key.strip()] = value.strip()

    return values


def main() -> None:
    config = load_env_file()

    repository = InfluxDBRepository(
        url=config.get("INFLUXDB_URL"),
        token=config.get("INFLUXDB_TOKEN"),
        org=config.get("INFLUXDB_ORG"),
        bucket=config.get("INFLUXDB_BUCKET"),
    )

    try:
        if repository.health_check():
            print("InfluxDB connection successful!")
            print("Authentication successful!")
            print("Server is reachable.")
        else:
            print("InfluxDB health check failed.")

    finally:
        repository.close()


if __name__ == "__main__":
    main()
