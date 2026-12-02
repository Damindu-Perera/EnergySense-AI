
from typing import Optional

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from backend.app.core.config import settings


class InfluxDBRepository:
    """Repository for reading and writing EnergySense AI telemetry."""

    MEASUREMENT = "energy_telemetry"

    TELEMETRY_FIELDS = (
        "power_w",
        "voltage_v",
        "current_a",
        "energy_wh",
        "frequency_hz",
        "power_factor",
        "state",
        "operating_mode",
    )

    def __init__(
        self,
        url: Optional[str] = None,
        token: Optional[str] = None,
        org: Optional[str] = None,
        bucket: Optional[str] = None,
        client=None,
        site_id: Optional[str] = None,
    ):
        self.url = url or settings.influxdb_url
        self.token = token or settings.influxdb_token
        self.org = org or settings.influxdb_org
        self.bucket = bucket or settings.influxdb_bucket
        self.site_id = site_id or settings.site_id

        if not self.token:
            raise ValueError("InfluxDB token is required.")

        self._client = client or InfluxDBClient(
            url=self.url,
            token=self.token,
            org=self.org,
        )

        self._write_api = self._client.write_api(
            write_options=SYNCHRONOUS
        )

    def create_point(self, reading, device_type: str) -> Point:
        """Convert telemetry reading into an InfluxDB Point."""
        return (
            Point(self.MEASUREMENT)
            .tag("site_id", reading.site_id)
            .tag("device_id", reading.device_id)
            .tag("device_type", device_type)
            .field("power_w", reading.power_w)
            .field("voltage_v", reading.voltage_v)
            .field("current_a", reading.current_a)
            .field("energy_wh", reading.energy_wh)
            .field("frequency_hz", reading.frequency_hz)
            .field("power_factor", reading.power_factor)
            .field("state", reading.state)
            .field("operating_mode", reading.operating_mode)
            .time(reading.timestamp, WritePrecision.S)
        )

    def write_reading(self, reading, device_type: str) -> None:
        """Write a telemetry reading to InfluxDB."""
        point = self.create_point(reading, device_type)

        self._write_api.write(
            bucket=self.bucket,
            org=self.org,
            record=point,
        )

    def _build_pivot_query(
        self,
        start: str,
        device_id: Optional[str] = None,
    ) -> str:
        """Build a Flux query that converts telemetry fields into columns."""

        device_filter = ""

        if device_id:
            device_filter = (
                '|> filter(fn: (r) => '
                f'r["device_id"] == "{device_id}")\n'
            )

        fields_filter = " or ".join(
            f'r["_field"] == "{field}"'
            for field in self.TELEMETRY_FIELDS
        )

        return (
            f'from(bucket: "{self.bucket}")\n'
            f'|> range(start: {start})\n'
            f'|> filter(fn: (r) => '
            f'r["_measurement"] == "{self.MEASUREMENT}")\n'
            '|> filter(fn: (r) => '
            f'r["site_id"] == "{self.site_id}")\n'
            f'|> filter(fn: (r) => {fields_filter})\n'
            f'{device_filter}'
            '|> pivot(\n'
            '    rowKey: ["_time", "site_id", "device_id", '
            '"device_type"],\n'
            '    columnKey: ["_field"],\n'
            '    valueColumn: "_value"\n'
            ')\n'
            '|> sort(columns: ["_time"])'
        )

    def _build_energy_history_query(
        self,
        start: str = "-24h",
        window: str = "1h",
        device_id: Optional[str] = None,
    ) -> str:
        """
        Build a Flux query for historical energy aggregation.

        energy_wh represents energy consumed during one telemetry
        interval. Therefore, values must be summed within each window.
        """

        device_filter = ""

        if device_id:
            device_filter = (
                '|> filter(fn: (r) => '
                f'r["device_id"] == "{device_id}")\n'
            )

        return (
            f'from(bucket: "{self.bucket}")\n'
            f'|> range(start: {start})\n'
            f'|> filter(fn: (r) => '
            f'r["_measurement"] == "{self.MEASUREMENT}")\n'
            '|> filter(fn: (r) => '
            f'r["site_id"] == "{self.site_id}")\n'
            '|> filter(fn: (r) => r["_field"] == "energy_wh")\n'
            f'{device_filter}'
            f'|> aggregateWindow(every: {window}, fn: sum, '
            'createEmpty: false, timeSrc: "_start")\n'
            '|> sort(columns: ["_time"])'
        )

    @staticmethod
    def _record_to_dict(record) -> dict:
        """Convert an InfluxDB telemetry record into a dictionary."""
        values = record.values

        return {
            "time": values.get("_time"),
            "site_id": values.get("site_id"),
            "device_id": values.get("device_id"),
            "device_type": values.get("device_type"),
            "power_w": values.get("power_w"),
            "voltage_v": values.get("voltage_v"),
            "current_a": values.get("current_a"),
            "energy_wh": values.get("energy_wh"),
            "frequency_hz": values.get("frequency_hz"),
            "power_factor": values.get("power_factor"),
            "state": values.get("state", "UNKNOWN"),
            "operating_mode": values.get("operating_mode", "UNKNOWN"),
        }

    @staticmethod
    def _energy_record_to_dict(record) -> dict:
        """Convert an aggregated energy record into a dictionary."""
        values = record.values

        return {
            "time": values.get("_time"),
            "site_id": values.get("site_id"),
            "device_id": values.get("device_id"),
            "device_type": values.get("device_type"),
            "energy_wh": float(values.get("_value") or 0),
        }

    def get_latest_readings(
        self,
        lookback: str = "-30d",
    ) -> list[dict]:
        """Retrieve the latest telemetry reading for each device."""

        query = self._build_pivot_query(start=lookback)

        query += (
            '\n|> group(columns: ["device_id"])'
            '\n|> sort(columns: ["_time"], desc: true)'
            '\n|> limit(n: 1)'
        )

        tables = self._client.query_api().query(
            query=query,
            org=self.org,
        )

        readings = []

        for table in tables:
            for record in table.records:
                readings.append(self._record_to_dict(record))

        return readings

    def get_device_readings(
        self,
        device_id: str,
        start: str = "-24h",
    ) -> list[dict]:
        """Retrieve historical telemetry for a specific device."""

        query = self._build_pivot_query(
            start=start,
            device_id=device_id,
        )

        tables = self._client.query_api().query(
            query=query,
            org=self.org,
        )

        readings = []

        for table in tables:
            for record in table.records:
                readings.append(self._record_to_dict(record))

        return readings

    def get_energy_history(
        self,
        start: str = "-24h",
        window: str = "1h",
        device_id: Optional[str] = None,
    ) -> list[dict]:
        """
        Retrieve historical energy consumption aggregated into windows.

        Each result represents energy consumed in Wh by one device
        during the corresponding time window.
        """

        query = self._build_energy_history_query(
            start=start,
            window=window,
            device_id=device_id,
        )

        tables = self._client.query_api().query(
            query=query,
            org=self.org,
        )

        readings = []

        for table in tables:
            for record in table.records:
                readings.append(
                    self._energy_record_to_dict(record)
                )

        return sorted(
            readings,
            key=lambda reading: reading["time"],
        )

    def health_check(self) -> bool:
        """Check whether InfluxDB is available."""
        try:
            return self._client.ping()
        except Exception:
            return False

    def close(self) -> None:
        """Close the repository's resources."""

        if self._write_api:
            self._write_api.close()

        if self._client:
            self._client.close()
