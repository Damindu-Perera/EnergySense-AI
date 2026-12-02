
from unittest.mock import Mock

import pytest

from backend.app.services.energy_service import EnergyService


@pytest.fixture
def mock_repository():
    return Mock()


@pytest.fixture
def energy_service(mock_repository):
    return EnergyService(repository=mock_repository)


@pytest.fixture
def sample_readings():
    return [
        {
            "device_id": "hvac_001",
            "device_type": "hvac",
            "power_w": 3500.0,
            "voltage_v": 230.0,
            "current_a": 15.22,
            "energy_wh": 4.86,
            "frequency_hz": 50.0,
            "power_factor": 0.95,
            "state": "RUNNING",
            "operating_mode": "HVAC_ACTIVE",
            "time": "2026-11-30T18:00:00+00:00",
        },
        {
            "device_id": "heater_001",
            "device_type": "water_heater",
            "power_w": 2000.0,
            "voltage_v": 230.0,
            "current_a": 8.70,
            "energy_wh": 2.78,
            "frequency_hz": 50.0,
            "power_factor": 0.95,
            "state": "STANDBY",
            "operating_mode": "HEATER_IDLE",
            "time": "2026-11-30T18:00:00+00:00",
        },
        {
            "device_id": "fridge_001",
            "device_type": "refrigerator",
            "power_w": 4.5,
            "voltage_v": 230.0,
            "current_a": 0.02,
            "energy_wh": 0.006,
            "frequency_hz": 50.0,
            "power_factor": 0.95,
            "state": "STANDBY",
            "operating_mode": "COMPRESSOR_IDLE",
            "time": "2026-11-30T18:00:00+00:00",
        },
    ]


# ---------------------------------------------------------
# Latest reading tests
# ---------------------------------------------------------


def test_get_latest_readings_returns_repository_data(
    energy_service,
    mock_repository,
    sample_readings,
):
    mock_repository.get_latest_readings.return_value = sample_readings

    result = energy_service.get_latest_readings()

    assert result == sample_readings

    mock_repository.get_latest_readings.assert_called_once_with(
        lookback="-30d"
    )


def test_get_latest_readings_passes_custom_lookback(
    energy_service,
    mock_repository,
    sample_readings,
):
    mock_repository.get_latest_readings.return_value = sample_readings

    energy_service.get_latest_readings(lookback="-7d")

    mock_repository.get_latest_readings.assert_called_once_with(
        lookback="-7d"
    )


# ---------------------------------------------------------
# Current power summary tests
# ---------------------------------------------------------


def test_current_power_summary_calculates_correct_values(
    energy_service,
    mock_repository,
    sample_readings,
):
    mock_repository.get_latest_readings.return_value = sample_readings

    result = energy_service.get_current_power_summary()

    assert result["total_power_w"] == 5504.5
    assert result["average_power_w"] == pytest.approx(
        1834.833333,
        rel=1e-5,
    )

    assert result["device_count"] == 3
    assert result["active_device_count"] == 1

    assert result["highest_consuming_device"] == "hvac_001"
    assert result["highest_consuming_device_power_w"] == 3500.0

    assert result["devices"] == sample_readings


def test_current_power_summary_returns_empty_summary(
    energy_service,
    mock_repository,
):
    mock_repository.get_latest_readings.return_value = []

    result = energy_service.get_current_power_summary()

    assert result == {
        "total_power_w": 0.0,
        "average_power_w": 0.0,
        "device_count": 0,
        "active_device_count": 0,
        "highest_consuming_device": None,
        "highest_consuming_device_power_w": 0.0,
        "devices": [],
    }


def test_current_power_summary_counts_active_devices(
    energy_service,
    mock_repository,
):
    mock_repository.get_latest_readings.return_value = [
        {
            "device_id": "hvac_001",
            "power_w": 500.0,
            "state": "RUNNING",
        },
        {
            "device_id": "light_001",
            "power_w": 50.0,
            "state": "ON",
        },
        {
            "device_id": "heater_001",
            "power_w": 200.0,
            "state": "STANDBY",
        },
        {
            "device_id": "fridge_001",
            "power_w": 5.0,
            "state": "STANDBY",
        },
        {
            "device_id": "washer_001",
            "power_w": 0.0,
            "state": "OFF",
        },
        {
            "device_id": "unknown_001",
            "power_w": 10.0,
            "state": "UNKNOWN",
        },
    ]

    result = energy_service.get_current_power_summary()

    assert result["device_count"] == 6
    assert result["active_device_count"] == 2


def test_missing_device_state_is_not_counted_as_active(
    energy_service,
    mock_repository,
):
    mock_repository.get_latest_readings.return_value = [
        {
            "device_id": "device_001",
            "power_w": 100.0,
        },
        {
            "device_id": "device_002",
            "power_w": 200.0,
            "state": None,
        },
    ]

    result = energy_service.get_current_power_summary()

    assert result["device_count"] == 2
    assert result["active_device_count"] == 0


def test_device_state_comparison_is_case_insensitive(
    energy_service,
    mock_repository,
):
    mock_repository.get_latest_readings.return_value = [
        {
            "device_id": "device_001",
            "power_w": 100.0,
            "state": "running",
        },
        {
            "device_id": "device_002",
            "power_w": 100.0,
            "state": "on",
        },
        {
            "device_id": "device_003",
            "power_w": 100.0,
            "state": "standby",
        },
    ]

    result = energy_service.get_current_power_summary()

    assert result["active_device_count"] == 2


# ---------------------------------------------------------
# Device history tests
# ---------------------------------------------------------


def test_get_device_history_returns_repository_data(
    energy_service,
    mock_repository,
):
    expected_history = [
        {
            "device_id": "hvac_001",
            "power_w": 3000.0,
        },
        {
            "device_id": "hvac_001",
            "power_w": 3500.0,
        },
    ]

    mock_repository.get_device_readings.return_value = expected_history

    result = energy_service.get_device_history(
        device_id="hvac_001",
    )

    assert result == expected_history

    mock_repository.get_device_readings.assert_called_once_with(
        device_id="hvac_001",
        start="-24h",
    )


# ---------------------------------------------------------
# Historical energy tests
# ---------------------------------------------------------


def test_get_energy_history_returns_repository_data(
    energy_service,
    mock_repository,
):
    expected_history = [
        {
            "time": "2026-11-30T12:00:00+00:00",
            "site_id": "home_001",
            "device_id": "hvac_001",
            "device_type": "hvac",
            "energy_wh": 25.5,
        },
        {
            "time": "2026-11-30T13:00:00+00:00",
            "site_id": "home_001",
            "device_id": "hvac_001",
            "device_type": "hvac",
            "energy_wh": 30.2,
        },
    ]

    mock_repository.get_energy_history.return_value = expected_history

    result = energy_service.get_energy_history()

    assert result == expected_history

    mock_repository.get_energy_history.assert_called_once_with(
        start="-24h",
        window="1h",
        device_id=None,
    )


def test_get_energy_history_passes_custom_parameters(
    energy_service,
    mock_repository,
):
    mock_repository.get_energy_history.return_value = []

    result = energy_service.get_energy_history(
        start="-7d",
        window="1d",
        device_id="hvac_001",
    )

    assert result == []

    mock_repository.get_energy_history.assert_called_once_with(
        start="-7d",
        window="1d",
        device_id="hvac_001",
    )


def test_get_energy_history_returns_empty_list(
    energy_service,
    mock_repository,
):
    mock_repository.get_energy_history.return_value = []

    result = energy_service.get_energy_history()

    assert result == []


# ---------------------------------------------------------
# Cleanup tests
# ---------------------------------------------------------


def test_close_closes_repository(
    energy_service,
    mock_repository,
):
    energy_service.close()

    mock_repository.close.assert_called_once()
