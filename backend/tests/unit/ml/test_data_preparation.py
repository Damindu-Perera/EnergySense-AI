
import pandas as pd
import pytest

from backend.app.ml.data_preparation import EnergyDataPreparator


class FakeEnergyService:
    def __init__(self, records=None):
        self.records = records or []
        self.closed = False

    def get_energy_history(self, start="-30d", window="1h"):
        return self.records

    def close(self):
        self.closed = True


def test_fetch_energy_history():
    service = FakeEnergyService([
        {
            "time": "2026-12-01T10:00:00Z",
            "device_id": "hvac_001",
            "energy_wh": 1200,
        }
    ])

    preparator = EnergyDataPreparator(service)

    result = preparator.fetch_energy_history()

    assert len(result) == 1
    assert result.iloc[0]["device_id"] == "hvac_001"


def test_fetch_empty_history():
    preparator = EnergyDataPreparator(
        FakeEnergyService()
    )

    result = preparator.fetch_energy_history()

    assert result.empty
    assert "energy_kwh" in result.columns


def test_clean_energy_data():
    dataframe = pd.DataFrame([
        {
            "time": "2026-12-01T10:00:00Z",
            "device_id": "hvac_001",
            "energy_wh": 1200,
        },
        {
            "time": "2026-12-01T11:00:00Z",
            "device_id": "fridge_001",
            "energy_wh": -100,
        },
        {
            "time": "invalid",
            "device_id": "light_001",
            "energy_wh": 100,
        },
    ])

    result = EnergyDataPreparator.clean_energy_data(
        dataframe
    )

    assert len(result) == 1
    assert result.iloc[0]["energy_kwh"] == 1.2


def test_aggregate_household_energy():
    dataframe = pd.DataFrame([
        {
            "time": pd.Timestamp("2026-12-01T10:00:00Z"),
            "device_id": "hvac_001",
            "energy_wh": 1200,
        },
        {
            "time": pd.Timestamp("2026-12-01T10:00:00Z"),
            "device_id": "fridge_001",
            "energy_wh": 150,
        },
        {
            "time": pd.Timestamp("2026-12-01T11:00:00Z"),
            "device_id": "hvac_001",
            "energy_wh": 1000,
        },
    ])

    result = EnergyDataPreparator.aggregate_household_energy(
        dataframe
    )

    assert len(result) == 2
    assert result.iloc[0]["energy_wh"] == 1350
    assert result.iloc[0]["energy_kwh"] == 1.35


def test_identify_missing_hours():
    dataframe = pd.DataFrame({
        "time": pd.to_datetime([
            "2026-12-01T10:00:00Z",
            "2026-12-01T12:00:00Z",
        ])
    })

    missing = EnergyDataPreparator.identify_missing_hours(
        dataframe
    )

    assert len(missing) == 1
    assert missing[0] == pd.Timestamp(
        "2026-12-01T11:00:00Z"
    )


def test_close_service():
    service = FakeEnergyService()
    preparator = EnergyDataPreparator(service)

    preparator.close()

    assert service.closed is True


def test_missing_required_column():
    dataframe = pd.DataFrame([
        {
            "time": "2026-12-01T10:00:00Z",
            "energy_wh": 100,
        }
    ])

    with pytest.raises(ValueError):
        EnergyDataPreparator.clean_energy_data(
            dataframe
        )
