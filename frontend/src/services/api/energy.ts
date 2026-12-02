
import type {
  EnergySummary,
  EnergyHistoryResponse,
  EnergyHistoryParams,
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
