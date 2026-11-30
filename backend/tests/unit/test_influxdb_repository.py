from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from backend.app.repositories.influxdb_repository import (
    InfluxDBRepository,
)
from iot.simulator.models import TelemetryReading


@pytest.fixture
def telemetry_reading() -> TelemetryReading:
    return TelemetryReading(
        schema_version="1.0",
        site_id="home_001",
        device_id="hvac_001",
        timestamp=datetime(
            2026,
            11,
            30,
            12,
            0,
            0,
            tzinfo=timezone.utc,
        ),
        power_w=1500.0,
        voltage_v=230.0,
        current_a=6.87,
        energy_wh=2.083,
        frequency_hz=50.0,
        power_factor=0.95,
    )


@pytest.fixture
def mocked_influx_client():
    client = Mock()
    write_api = Mock()

    client.write_api.return_value = write_api
    client.ping.return_value = True

    return client, write_api


def test_repository_initializes_with_configuration(
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    repository = InfluxDBRepository(
        url="http://localhost:8086",
        token="test-token",
        org="energysense",
        bucket="energy",
        client=client,
    )

    assert repository.url == "http://localhost:8086"
    assert repository.org == "energysense"
    assert repository.bucket == "energy"

    client.write_api.assert_called_once()


def test_create_point_contains_expected_measurement_and_data(
    telemetry_reading,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
    )

    point = repository.create_point(
        telemetry_reading,
        device_type="hvac",
    )

    line_protocol = point.to_line_protocol()

    assert "energy_telemetry" in line_protocol
    assert "site_id=home_001" in line_protocol
    assert "device_id=hvac_001" in line_protocol
    assert "device_type=hvac" in line_protocol

    assert "power_w=1500" in line_protocol
    assert "voltage_v=230" in line_protocol
    assert "current_a=6.87" in line_protocol
    assert "energy_wh=2.083" in line_protocol
    assert "frequency_hz=50" in line_protocol
    assert "power_factor=0.95" in line_protocol


def test_write_reading_calls_influxdb_write_api(
    telemetry_reading,
    mocked_influx_client,
):
    client, write_api = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        org="energysense",
        bucket="energy",
        client=client,
    )

    repository.write_reading(
        telemetry_reading,
        device_type="hvac",
    )

    write_api.write.assert_called_once()

    call_kwargs = write_api.write.call_args.kwargs

    assert call_kwargs["bucket"] == "energy"
    assert call_kwargs["org"] == "energysense"
    assert call_kwargs["record"] is not None


def test_health_check_returns_true_when_database_is_available(
    mocked_influx_client,
):
    client, _ = mocked_influx_client
    client.ping.return_value = True

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
    )

    assert repository.health_check() is True


def test_health_check_returns_false_when_database_is_unavailable(
    mocked_influx_client,
):
    client, _ = mocked_influx_client
    client.ping.side_effect = Exception("Connection failed")

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
    )

    assert repository.health_check() is False


def test_close_closes_write_api_and_client(
    mocked_influx_client,
):
    client, write_api = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
    )

    repository.close()

    write_api.close.assert_called_once()
    client.close.assert_called_once()


def test_repository_requires_token(monkeypatch):
    monkeypatch.delenv("INFLUXDB_TOKEN", raising=False)

    with pytest.raises(
        ValueError,
        match="INFLUXDB_TOKEN must be configured",
    ):
        InfluxDBRepository()
