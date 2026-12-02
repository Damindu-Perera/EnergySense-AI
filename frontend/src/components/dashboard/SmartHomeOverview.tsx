
import { useQuery } from "@tanstack/react-query";

import {
  AirVent,
  Lightbulb,
  Refrigerator,
  WashingMachine,
  Heater,
  Cpu,
  MapPin,
  Zap,
} from "lucide-react";

import { getCurrentEnergy } from "../../services/api/energy";

import type { TelemetryReading } from "../../types/energy";

function getDeviceIcon(deviceType: string | null) {
  const type = deviceType?.toLowerCase() ?? "";

  if (type.includes("hvac")) return AirVent;
  if (type.includes("heater")) return Heater;
  if (type.includes("fridge") || type.includes("refrigerator")) {
    return Refrigerator;
  }
  if (type.includes("light")) return Lightbulb;
  if (type.includes("washer") || type.includes("washing")) {
    return WashingMachine;
  }

  return Cpu;
}

function getDeviceColor(deviceType: string | null) {
  const type = deviceType?.toLowerCase() ?? "";

  if (type.includes("hvac")) return "text-sky-400 bg-sky-400/10";
  if (type.includes("heater")) return "text-orange-400 bg-orange-400/10";
  if (type.includes("fridge")) return "text-blue-400 bg-blue-400/10";
  if (type.includes("light")) return "text-amber-400 bg-amber-400/10";
  if (type.includes("washer")) return "text-violet-400 bg-violet-400/10";

  return "text-slate-400 bg-slate-400/10";
}

function getDeviceLocation(deviceType: string | null) {
  const locations: Record<string, string> = {
    hvac: "Living Area",
    heater: "Utility Room",
    water_heater: "Utility Room",
    fridge: "Kitchen",
    refrigerator: "Kitchen",
    light: "Main Floor",
    lighting: "Main Floor",
    washer: "Laundry Area",
    washing_machine: "Laundry Area",
  };

  return locations[deviceType?.toLowerCase() ?? ""] ?? "Home";
}

function formatDeviceName(deviceType: string | null, deviceId: string) {
  if (!deviceType) return deviceId;

  return deviceType
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function formatPower(powerW: number | null) {
  if (powerW === null) return "N/A";

  if (powerW >= 1000) {
    return `${(powerW / 1000).toFixed(2)} kW`;
  }

  return `${powerW.toFixed(1)} W`;
}

function normalizeState(state: string | null | undefined) {
  return (state ?? "UNKNOWN").toUpperCase();
}

function getStatusColor(state: string | null | undefined) {
  const normalized = normalizeState(state);

  if (["RUNNING", "ON"].includes(normalized)) {
    return {
      text: "text-green-400",
      dot: "bg-green-400",
      label: normalized === "ON" ? "On" : "Running",
    };
  }

  if (normalized === "UNKNOWN") {
    return {
      text: "text-amber-400",
      dot: "bg-amber-400",
      label: "Unknown",
    };
  }

  return {
    text: "text-slate-400",
    dot: "bg-slate-500",
    label: normalized.charAt(0) + normalized.slice(1).toLowerCase(),
  };
}

function DeviceCard({ device }: { device: TelemetryReading }) {
  const Icon = getDeviceIcon(device.device_type);
  const colors = getDeviceColor(device.device_type);
  const status = getStatusColor(device.state);

  return (
    <div className="group rounded-xl border border-white/[0.06] bg-[#0F1725] p-4 transition duration-200 hover:border-sky-400/20 hover:bg-[#131F30]">
      <div className="flex items-start justify-between gap-3">
        <div className={`rounded-xl p-3 ${colors}`}>
          <Icon className="h-5 w-5" />
        </div>

        <div className="flex items-center gap-1.5">
          <span className={`h-1.5 w-1.5 rounded-full ${status.dot}`} />
          <span className={`text-[10px] font-medium ${status.text}`}>
            {status.label}
          </span>
        </div>
      </div>

      <div className="mt-4">
        <h3 className="text-sm font-semibold text-white">
          {formatDeviceName(device.device_type, device.device_id)}
        </h3>

        <div className="mt-1 flex items-center gap-1 text-xs text-slate-500">
          <MapPin className="h-3 w-3" />
          {getDeviceLocation(device.device_type)}
        </div>
      </div>

      <div className="mt-4 flex items-end justify-between border-t border-white/[0.05] pt-3">
        <div>
          <p className="text-[10px] uppercase tracking-wider text-slate-500">
            Current power
          </p>

          <p className="mt-1 text-base font-bold text-white">
            {formatPower(device.power_w)}
          </p>
        </div>

        <Zap className="mb-1 h-4 w-4 text-sky-400/60 transition group-hover:text-sky-400" />
      </div>
    </div>
  );
}

function SmartHomeOverview() {
  const {
    data,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["current-energy"],
    queryFn: getCurrentEnergy,
    refetchInterval: 10_000,
  });

  const devices = data?.devices ?? [];

  return (
    <section className="rounded-2xl border border-white/[0.06] bg-[#151E2E] p-5 sm:p-6">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div>
          <h2 className="font-semibold text-white">
            Smart Home Overview
          </h2>

          <p className="mt-1 text-xs text-slate-400">
            Your connected home appliances
          </p>
        </div>

        <div className="rounded-xl bg-sky-400/10 p-2.5">
          <Cpu className="h-5 w-5 text-sky-400" />
        </div>
      </div>

      <div className="mb-4 flex items-center justify-between">
        <span className="text-xs text-slate-500">
          Home · home_001
        </span>

        <span className="text-xs font-medium text-sky-400">
          {data ? `${data.device_count} devices` : "Connecting..."}
        </span>
      </div>

      {isLoading && (
        <div className="flex min-h-48 items-center justify-center text-sm text-slate-400">
          Loading connected appliances...
        </div>
      )}

      {isError && (
        <div className="flex min-h-48 items-center justify-center text-sm text-red-400">
          Unable to retrieve device information.
        </div>
      )}

      {!isLoading && !isError && devices.length === 0 && (
        <div className="flex min-h-48 items-center justify-center text-sm text-slate-400">
          No connected appliances found.
        </div>
      )}

      {!isLoading && !isError && devices.length > 0 && (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          {devices.map((device) => (
            <DeviceCard
              key={device.device_id}
              device={device}
            />
          ))}
        </div>
      )}
    </section>
  );
}

export default SmartHomeOverview;
