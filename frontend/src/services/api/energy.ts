
import type {
  EnergySummary,
  EnergyHistoryResponse,
  EnergyHistoryParams,
  EnergyForecast,
  ForecastHorizon,
  MultiHorizonForecast,
} from "../../types/energy";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8001";

// Fetch current energy information
export async function getCurrentEnergy(): Promise<EnergySummary> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/energy/current`
  );

  if (!response.ok) {
    throw new Error(
      `Failed to fetch energy data: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}

// Fetch historical energy information
export async function getEnergyHistory(
  params: EnergyHistoryParams = {}
): Promise<EnergyHistoryResponse> {
  const queryParams = new URLSearchParams();

  if (params.start) {
    queryParams.set("start", params.start);
  }

  if (params.window) {
    queryParams.set("window", params.window);
  }

  if (params.device_id) {
    queryParams.set("device_id", params.device_id);
  }

  const queryString = queryParams.toString();

  const url = `${API_BASE_URL}/api/v1/energy/history${
    queryString ? `?${queryString}` : ""
  }`;

  const response = await fetch(url);

  if (!response.ok) {
    throw new Error(
      `Failed to fetch historical energy data: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}

// Fetch AI next-hour energy forecast
export async function getNextHourForecast(): Promise<EnergyForecast> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/forecast/next-hour`
  );

  if (!response.ok) {
    throw new Error(
      `Failed to fetch energy forecast: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}

// Fetch multi-horizon energy forecasts
export async function getMultiHorizonForecast(
  horizon: ForecastHorizon
): Promise<MultiHorizonForecast> {
  const endpoints: Record<ForecastHorizon, string> = {
    "24h": "next-24-hours",
    "7d": "next-7-days",
    "30d": "next-30-days",
  };

  const response = await fetch(
    `${API_BASE_URL}/api/v1/forecast/${endpoints[horizon]}`
  );

  if (!response.ok) {
    throw new Error(
      `Failed to fetch ${horizon} forecast: ${response.status} ${response.statusText}`
    );
  }

  return response.json();
}
