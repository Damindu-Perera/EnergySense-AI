from .models import DeviceConfig


# ─────────────────────────────────────────────
# SIMULATION SETTINGS
# ─────────────────────────────────────────────

SITE_ID = "home_001"

VOLTAGE_V = 230.0

FREQUENCY_HZ = 50.0

SIMULATION_INTERVAL_SECONDS = 5.0


# ─────────────────────────────────────────────
# DEVICE CONFIGURATIONS
# ─────────────────────────────────────────────

DEVICE_CONFIGS = [
    DeviceConfig(
        device_id="hvac_001",
        name="HVAC System",
        device_type="hvac",
        location="Living Room",
        rated_power_w=3500,
        power_factor=0.95,
    ),
    DeviceConfig(
        device_id="heater_001",
        name="Water Heater",
        device_type="water_heater",
        location="Utility Room",
        rated_power_w=2000,
        power_factor=0.98,
    ),
    DeviceConfig(
        device_id="fridge_001",
        name="Refrigerator",
        device_type="refrigerator",
        location="Kitchen",
        rated_power_w=200,
        power_factor=0.85,
    ),
    DeviceConfig(
        device_id="light_001",
        name="Lighting",
        device_type="lighting",
        location="Main Floor",
        rated_power_w=500,
        power_factor=0.98,
    ),
    DeviceConfig(
        device_id="washer_001",
        name="Washing Machine",
        device_type="washing_machine",
        location="Laundry Room",
        rated_power_w=2200,
        power_factor=0.90,
    ),
]