
"""
API tests for EnergySense AI energy endpoints.
"""

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import energy


client = TestClient(app)


class MockEnergyService:
    """Mock EnergyService for API testing."""

    def __init__(self):
        self.closed = False

    def get_current_power_summary(self, lookback="-24h"):
        return {
            "total_power_w": 5500.0,
            "average_power_w": 1833.33,
            "device_count": 3,
            "active_device_count": 2,
            "highest_consuming_device": "hvac_001",
            "highest_consuming_device_power_w": 3500.0,
            "devices": [
                {
                    "time": "2026-11-30T18:00:00Z",
                    "site_id": "home_001",
                    "device_id": "fridge_001",
                    "device_type": "fridge",
                    "power_w": 100.0,
                    "voltage_v": 230.0,
                    "current_a": 0.435,
                    "energy_wh": 10.0,
                    "frequency_hz": 50.0,
                    "power_factor": 0.95,
                }
            ],
        }

    def get_energy_history(
        self,
        start="-24h",
        window="1h",
        device_id=None,
    ):
        return [
            {
                "time": "2026-11-30T12:00:00Z",
                "site_id": "home_001",
                "device_id": "hvac_001",
                "device_type": "hvac",
                "energy_wh": 25.5,
            },
            {
                "time": "2026-11-30T13:00:00Z",
                "site_id": "home_001",
                "device_id": "hvac_001",
                "device_type": "hvac",
                "energy_wh": 30.2,
            },
        ]

    def close(self):
        self.closed = True


# ---------------------------------------------------------
# Current energy endpoint tests
# ---------------------------------------------------------


def test_energy_current_endpoint_success(monkeypatch):
    """Test successful current energy summary response."""

    mock_service = MockEnergyService()

    monkeypatch.setattr(
        energy,
        "EnergyService",
        lambda: mock_service,
    )

    response = client.get("/api/v1/energy/current")

    assert response.status_code == 200

    data = response.json()

    assert data["total_power_w"] == 5500.0
    assert data["average_power_w"] == 1833.33
    assert data["device_count"] == 3
    assert data["active_device_count"] == 2

    assert data["highest_consuming_device"] == "hvac_001"
    assert data["highest_consuming_device_power_w"] == 3500.0

    assert len(data["devices"]) == 1
    assert data["devices"][0]["device_id"] == "fridge_001"

    assert mock_service.closed is True


def test_energy_current_endpoint_service_error(monkeypatch):
    """Test API error handling when the service fails."""

    class FailingEnergyService:
        def __init__(self):
            self.closed = False

        def get_current_power_summary(self, lookback="-24h"):
            raise RuntimeError("Simulated service failure")

        def close(self):
            self.closed = True

    mock_service = FailingEnergyService()

    monkeypatch.setattr(
        energy,
        "EnergyService",
        lambda: mock_service,
    )

    response = client.get("/api/v1/energy/current")

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Unable to retrieve energy data."
    }

    assert mock_service.closed is True


# ---------------------------------------------------------
# Historical energy endpoint tests
# ---------------------------------------------------------


def test_energy_history_endpoint_success(monkeypatch):
    """Test successful historical energy response."""

    mock_service = MockEnergyService()

    monkeypatch.setattr(
        energy,
        "EnergyService",
        lambda: mock_service,
    )

    response = client.get("/api/v1/energy/history")

    assert response.status_code == 200

    data = response.json()

    assert data["start"] == "-24h"
    assert data["window"] == "1h"
    assert data["device_id"] is None

    assert len(data["records"]) == 2

    assert data["records"][0]["device_id"] == "hvac_001"
    assert data["records"][0]["energy_wh"] == 25.5

    assert data["records"][1]["energy_wh"] == 30.2

    assert mock_service.closed is True


def test_energy_history_endpoint_passes_query_parameters(monkeypatch):
    """Test historical endpoint query parameter handling."""

    mock_service = MockEnergyService()

    monkeypatch.setattr(
        energy,
        "EnergyService",
        lambda: mock_service,
    )

    response = client.get(
        "/api/v1/energy/history",
        params={
            "start": "-7d",
            "window": "1d",
            "device_id": "hvac_001",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["start"] == "-7d"
    assert data["window"] == "1d"
    assert data["device_id"] == "hvac_001"

    assert mock_service.closed is True


def test_energy_history_endpoint_rejects_invalid_start():
    """Reject unsupported historical time ranges."""

    response = client.get(
        "/api/v1/energy/history",
        params={"start": "-90d"},
    )

    assert response.status_code == 422


def test_energy_history_endpoint_rejects_invalid_window():
    """Reject unsupported aggregation intervals."""

    response = client.get(
        "/api/v1/energy/history",
        params={"window": "5h"},
    )

    assert response.status_code == 422


def test_energy_history_endpoint_rejects_invalid_device_id():
    """Reject device identifiers containing invalid characters."""

    response = client.get(
        "/api/v1/energy/history",
        params={"device_id": "hvac 001"},
    )

    assert response.status_code == 422


def test_energy_history_endpoint_service_error(monkeypatch):
    """Test historical API error handling."""

    class FailingEnergyService:
        def __init__(self):
            self.closed = False

        def get_energy_history(
            self,
            start="-24h",
            window="1h",
            device_id=None,
        ):
            raise RuntimeError("Simulated history failure")

        def close(self):
            self.closed = True

    mock_service = FailingEnergyService()

    monkeypatch.setattr(
        energy,
        "EnergyService",
        lambda: mock_service,
    )

    response = client.get("/api/v1/energy/history")

    assert response.status_code == 503

    assert response.json() == {
        "detail": "Unable to retrieve historical energy data."
    }

    assert mock_service.closed is True
