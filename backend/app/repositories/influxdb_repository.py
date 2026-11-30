"""
InfluxDB repository for EnergySense AI telemetry.

This module is responsible for:
- Creating an InfluxDB connection
- Converting TelemetryReading objects into InfluxDB points
- Writing telemetry data to InfluxDB
- Checking database connectivity
- Closing database resources
"""

import os
from typing import Optional

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from iot.simulator.models import TelemetryReading


class InfluxDBRepository:
    """
    Repository responsible for storing telemetry in InfluxDB.
    """

    MEASUREMENT = "energy_telemetry"

    def __init__(
        self,
        url: Optional[str] = None,
        token: Optional[str] = None,
        org: Optional[str] = None,
        bucket: Optional[str] = None,
        client: Optional[InfluxDBClient] = None,
    ) -> None:
        """
        Initialize the InfluxDB repository.

        Configuration can be supplied directly or loaded from environment
        variables.
        """

        self.url = url or os.getenv(
            "INFLUXDB_URL",
            "http://localhost:8086",
        )

        self.token = token or os.getenv("INFLUXDB_TOKEN")

        self.org = org or os.getenv(
            "INFLUXDB_ORG",
            "energysense",
        )

        self.bucket = bucket or os.getenv(
            "INFLUXDB_BUCKET",
            "energy",
        )

        if not self.token:
            raise ValueError(
                "INFLUXDB_TOKEN must be configured"
            )

        self._client = client or InfluxDBClient(
            url=self.url,
            token=self.token,
            org=self.org,
        )

        self._write_api = self._client.write_api(
            write_options=SYNCHRONOUS
        )

    def create_point(
        self,
        reading: TelemetryReading,
        device_type: str = "unknown",
    ) -> Point:
        """
        Convert a telemetry reading into an InfluxDB Point.
        """

        return (
            Point(self.MEASUREMENT)
            .tag("site_id", reading.site_id)
            .tag("device_id", reading.device_id)
            .tag("device_type", device_type)
            .field("power_w", float(reading.power_w))
            .field("voltage_v", float(reading.voltage_v))
            .field("current_a", float(reading.current_a))
            .field("energy_wh", float(reading.energy_wh))
            .field("frequency_hz", float(reading.frequency_hz))
            .field("power_factor", float(reading.power_factor))
            .time(reading.timestamp, WritePrecision.NS)
        )

    def write_reading(
        self,
        reading: TelemetryReading,
        device_type: str = "unknown",
    ) -> None:
        """
        Write one telemetry reading to InfluxDB.
        """

        point = self.create_point(
            reading=reading,
            device_type=device_type,
        )

        self._write_api.write(
            bucket=self.bucket,
            org=self.org,
            record=point,
        )

    def health_check(self) -> bool:
        """
        Check whether the InfluxDB server is reachable.
        """

        try:
            return bool(self._client.ping())
        except Exception:
            return False

    def close(self) -> None:
        """
        Close the write API and InfluxDB client.
        """

        self._write_api.close()
        self._client.close()
