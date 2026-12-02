
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from backend.app.repositories.influxdb_repository import InfluxDBRepository
from iot.simulator.models import TelemetryReading


@pytest.fixture
def telemetry_reading():
    return TelemetryReading(
        schema_version="1.0",
        site_id="home_001",
        device_id="hvac_001",
        timestamp=datetime(
            2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc
        ),
        power_w=1500.0,
        voltage_v=230.0,
        current_a=6.87,
        energy_wh=2.083,
        frequency_hz=50.0,
        power_factor=0.95,
        state="RUNNING",
        operating_mode="HVAC_ACTIVE",
    )


@pytest.fixture
def mocked_influx_client():
    client = Mock()
    write_api = Mock()
    query_api = Mock()

    client.write_api.return_value = write_api
    client.query_api.return_value = query_api
    client.ping.return_value = True

    return client, write_api


@pytest.fixture
def repository(mocked_influx_client):
    client, _ = mocked_influx_client

    return InfluxDBRepository(
        url="http://localhost:8086",
        token="test-token",
        org="energysense",
        bucket="energy",
        client=client,
        site_id="home_001",
    )


def create_mock_record(
    device_id="hvac_001",
    power_w=1500.0,
    site_id="home_001",
    device_type="hvac",
    state="RUNNING",
    operating_mode="HVAC_ACTIVE",
):
    record = Mock()

    record.values = {
        "_time": datetime(
            2026, 11, 30, 12, 0, 0, tzinfo=timezone.utc
        ),
        "site_id": site_id,
        "device_id": device_id,
        "device_type": device_type,
        "power_w": power_w,
        "voltage_v": 230.0,
        "current_a": 6.87,
        "energy_wh": 2.083,
        "frequency_hz": 50.0,
        "power_factor": 0.95,
        "state": state,
        "operating_mode": operating_mode,
    }

    return record


def create_mock_table(records):
    table = Mock()
    table.records = records
    return table


# ---------------------------------------------------------
# Repository initialization
# ---------------------------------------------------------


def test_repository_initializes_with_configuration(mocked_influx_client):
    client, _ = mocked_influx_client

    repository = InfluxDBRepository(
        url="http://localhost:8086",
        token="test-token",
        org="energysense",
        bucket="energy",
        client=client,
        site_id="home_001",
    )

    assert repository.url == "http://localhost:8086"
    assert repository.org == "energysense"
    assert repository.bucket == "energy"
    assert repository.site_id == "home_001"

    client.write_api.assert_called_once()


def test_repository_uses_configured_site_id(mocked_influx_client):
    client, _ = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
        site_id="home_001",
    )

    assert repository.site_id == "home_001"


def test_repository_supports_custom_site_id(mocked_influx_client):
    client, _ = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
        site_id="office_001",
    )

    assert repository.site_id == "office_001"

    query = repository._build_pivot_query(start="-24h")

    assert 'r["site_id"] == "office_001"' in query


# ---------------------------------------------------------
# Point creation
# ---------------------------------------------------------


def test_create_point_contains_expected_measurement_and_data(
    telemetry_reading,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
        site_id="home_001",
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

    assert 'state="RUNNING"' in line_protocol
    assert 'operating_mode="HVAC_ACTIVE"' in line_protocol


# ---------------------------------------------------------
# Write tests
# ---------------------------------------------------------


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
        site_id="home_001",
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


# ---------------------------------------------------------
# Health check tests
# ---------------------------------------------------------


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


# ---------------------------------------------------------
# Cleanup tests
# ---------------------------------------------------------


def test_close_closes_write_api_and_client(mocked_influx_client):
    client, write_api = mocked_influx_client

    repository = InfluxDBRepository(
        token="test-token",
        client=client,
    )

    repository.close()

    write_api.close.assert_called_once()
    client.close.assert_called_once()


# ---------------------------------------------------------
# Configuration validation
# ---------------------------------------------------------


def test_repository_requires_token(monkeypatch):
    from backend.app.core.config import settings

    monkeypatch.setattr(
        settings,
        "influxdb_token",
        "",
    )

    with pytest.raises(
        ValueError,
        match="InfluxDB token is required",
    ):
        InfluxDBRepository()


# ---------------------------------------------------------
# Flux query builder tests
# ---------------------------------------------------------


def test_build_pivot_query_contains_expected_filters(repository):
    query = repository._build_pivot_query(start="-24h")

    assert 'from(bucket: "energy")' in query
    assert "range(start: -24h)" in query

    assert 'r["_measurement"] == "energy_telemetry"' in query
    assert 'r["site_id"] == "home_001"' in query

    for field in InfluxDBRepository.TELEMETRY_FIELDS:
        assert f'r["_field"] == "{field}"' in query

    assert "pivot(" in query


def test_build_pivot_query_filters_configured_site(repository):
    query = repository._build_pivot_query(start="-24h")

    assert 'r["site_id"] == "home_001"' in query


def test_build_pivot_query_filters_specific_device(repository):
    query = repository._build_pivot_query(
        start="-24h",
        device_id="hvac_001",
    )

    assert 'r["device_id"] == "hvac_001"' in query
    assert 'r["site_id"] == "home_001"' in query
    assert "range(start: -24h)" in query


# ---------------------------------------------------------
# Latest reading tests
# ---------------------------------------------------------


def test_get_latest_readings_returns_device_data(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    record = create_mock_record(
        device_id="hvac_001",
        power_w=1500.0,
    )

    table = create_mock_table([record])

    client.query_api.return_value.query.return_value = [table]

    readings = repository.get_latest_readings()

    assert len(readings) == 1

    reading = readings[0]

    assert reading["device_id"] == "hvac_001"
    assert reading["site_id"] == "home_001"
    assert reading["device_type"] == "hvac"

    assert reading["power_w"] == 1500.0
    assert reading["voltage_v"] == 230.0
    assert reading["current_a"] == 6.87
    assert reading["energy_wh"] == 2.083
    assert reading["frequency_hz"] == 50.0
    assert reading["power_factor"] == 0.95

    assert reading["state"] == "RUNNING"
    assert reading["operating_mode"] == "HVAC_ACTIVE"


def test_get_latest_readings_uses_lookback_parameter(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    client.query_api.return_value.query.return_value = []

    repository.get_latest_readings(lookback="-7d")

    query = client.query_api.return_value.query.call_args.kwargs["query"]

    assert "range(start: -7d)" in query
    assert 'r["site_id"] == "home_001"' in query
    assert 'group(columns: ["device_id"])' in query
    assert '|> sort(columns: ["_time"], desc: true)' in query
    assert "|> limit(n: 1)" in query


def test_get_latest_readings_returns_empty_list(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    client.query_api.return_value.query.return_value = []

    readings = repository.get_latest_readings()

    assert readings == []


# ---------------------------------------------------------
# Historical device reading tests
# ---------------------------------------------------------


def test_get_device_readings_returns_history(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    records = [
        create_mock_record(
            device_id="hvac_001",
            power_w=1000.0,
        ),
        create_mock_record(
            device_id="hvac_001",
            power_w=1500.0,
        ),
    ]

    table = create_mock_table(records)

    client.query_api.return_value.query.return_value = [table]

    readings = repository.get_device_readings(
        device_id="hvac_001",
    )

    assert len(readings) == 2

    assert readings[0]["device_id"] == "hvac_001"
    assert readings[0]["power_w"] == 1000.0

    assert readings[1]["device_id"] == "hvac_001"
    assert readings[1]["power_w"] == 1500.0


def test_get_device_readings_filters_device_and_time_range(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    client.query_api.return_value.query.return_value = []

    repository.get_device_readings(
        device_id="fridge_001",
        start="-7d",
    )

    query = client.query_api.return_value.query.call_args.kwargs["query"]

    assert 'r["device_id"] == "fridge_001"' in query
    assert 'r["site_id"] == "home_001"' in query
    assert "range(start: -7d)" in query


def test_get_device_readings_returns_empty_list(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    client.query_api.return_value.query.return_value = []

    readings = repository.get_device_readings(
        device_id="unknown_device",
    )

    assert readings == []


# ---------------------------------------------------------
# Historical energy aggregation tests
# ---------------------------------------------------------


def test_build_energy_history_query_contains_required_filters(repository):
    query = repository._build_energy_history_query(
        start="-24h",
        window="1h",
    )

    assert 'from(bucket: "energy")' in query
    assert "range(start: -24h)" in query
    assert 'r["_measurement"] == "energy_telemetry"' in query
    assert 'r["site_id"] == "home_001"' in query
    assert 'r["_field"] == "energy_wh"' in query
    assert "aggregateWindow(every: 1h, fn: sum" in query
    assert 'timeSrc: "_start"' in query


def test_build_energy_history_query_filters_device(repository):
    query = repository._build_energy_history_query(
        start="-7d",
        window="1d",
        device_id="hvac_001",
    )

    assert 'r["device_id"] == "hvac_001"' in query
    assert "range(start: -7d)" in query
    assert "aggregateWindow(every: 1d, fn: sum" in query


def test_energy_record_to_dict_converts_value_to_float():
    record = Mock()

    record.values = {
        "_time": datetime(
            2026, 11, 30, 12, 0, tzinfo=timezone.utc
        ),
        "site_id": "home_001",
        "device_id": "hvac_001",
        "device_type": "hvac",
        "_value": 2.083,
    }

    result = InfluxDBRepository._energy_record_to_dict(record)

    assert result["energy_wh"] == 2.083
    assert isinstance(result["energy_wh"], float)
    assert result["device_id"] == "hvac_001"


def test_get_energy_history_returns_aggregated_records(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    later = Mock()
    later.values = {
        "_time": datetime(
            2026, 11, 30, 13, 0, tzinfo=timezone.utc
        ),
        "site_id": "home_001",
        "device_id": "hvac_001",
        "device_type": "hvac",
        "_value": 3.5,
    }

    earlier = Mock()
    earlier.values = {
        "_time": datetime(
            2026, 11, 30, 12, 0, tzinfo=timezone.utc
        ),
        "site_id": "home_001",
        "device_id": "hvac_001",
        "device_type": "hvac",
        "_value": 2.5,
    }

    client.query_api.return_value.query.return_value = [
        create_mock_table([later, earlier])
    ]

    readings = repository.get_energy_history(
        start="-24h",
        window="1h",
    )

    assert len(readings) == 2
    assert readings[0]["energy_wh"] == 2.5
    assert readings[1]["energy_wh"] == 3.5
    assert readings[0]["time"] < readings[1]["time"]

    query = client.query_api.return_value.query.call_args.kwargs["query"]

    assert "aggregateWindow(every: 1h, fn: sum" in query


def test_get_energy_history_passes_device_filter(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    client.query_api.return_value.query.return_value = []

    readings = repository.get_energy_history(
        start="-7d",
        window="1d",
        device_id="hvac_001",
    )

    assert readings == []

    query = client.query_api.return_value.query.call_args.kwargs["query"]

    assert 'r["device_id"] == "hvac_001"' in query
    assert "range(start: -7d)" in query
    assert "aggregateWindow(every: 1d, fn: sum" in query


def test_get_energy_history_returns_empty_list(
    repository,
    mocked_influx_client,
):
    client, _ = mocked_influx_client

    client.query_api.return_value.query.return_value = []

    readings = repository.get_energy_history()

    assert readings == []
