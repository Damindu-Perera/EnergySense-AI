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

  // Device status metadata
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