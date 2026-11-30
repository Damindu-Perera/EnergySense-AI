import type { EnergySummary } from "../../types/energy";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export async function getCurrentEnergy(): Promise<EnergySummary> {
  const response = await fetch(
    `${API_BASE_URL}/api/v1/energy/current`,
  );

  if (!response.ok) {
    throw new Error(
      `Failed to fetch energy data: ${response.status} ${response.statusText}`,
    );
  }

  return response.json();
}
