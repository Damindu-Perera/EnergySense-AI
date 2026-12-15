
export interface TelemetryReading {
  time: string | null;
  site_id: string | null;
  device_id: string;
  device_type: string | null;

  power_w: number | null;
  voltage_v: number | null;
  current_a: number | null;
  energy_wh: number | null;
  frequency_hz: number | null;
  power_factor: number | null;

  state: string;
  operating_mode: string;
}

export interface EnergySummary {
  total_power_w: number;
  average_power_w: number;
  device_count: number;
  active_device_count: number;
  highest_consuming_device: string | null;
  highest_consuming_device_power_w: number;
  devices: TelemetryReading[];
}

export interface EnergyHistoryPoint {
  time: string;
  site_id: string;
  device_id: string;
  device_type: string | null;
  energy_wh: number;
}

export interface EnergyHistoryResponse {
  start: string;
  window: string;
  device_id: string | null;
  records: EnergyHistoryPoint[];
}

export type EnergyHistoryStart =
  | "-1h"
  | "-24h"
  | "-7d"
  | "-30d";

export type EnergyHistoryWindow =
  | "15m"
  | "1h"
  | "6h"
  | "1d";

export interface EnergyHistoryParams {
  start?: EnergyHistoryStart;
  window?: EnergyHistoryWindow;
  device_id?: string;
}

// AI energy forecasting response
export interface EnergyForecast {
  target_time: string;
  predicted_energy_kwh: number;
  unit: string;
  model: string;
}


export type ForecastHorizon = "24h" | "7d" | "30d";

export interface EnergyForecastPoint {
  target_time: string;
  predicted_energy_kwh: number;
}

export interface MultiHorizonForecast {
  horizon_hours: number;
  total_predicted_energy_kwh: number;
  average_hourly_energy_kwh: number;
  unit: string;
  model: string;
  forecast_type: string;
  forecasts: EnergyForecastPoint[];
}
