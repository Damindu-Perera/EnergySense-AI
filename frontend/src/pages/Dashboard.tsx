
import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  BatteryCharging,
  Cpu,
  Zap,
} from "lucide-react";

import EnergyHistoryChart from "../components/dashboard/EnergyHistoryChart";
import SmartHomeOverview from "../components/dashboard/SmartHomeOverview";
import DeviceConsumptionChart from "../components/dashboard/DeviceConsumptionChart";
import AIEnergyAssistant from "../components/dashboard/AIEnergyAssistant";

import { getCurrentEnergy, getEnergyHistory } from "../services/api/energy";
import EnergyForecastCard from "../components/dashboard/EnergyForecastCard";

function formatPower(power: number | undefined) {
  if (power === undefined || power === null) return "—";

  if (power >= 1000) {
    return `${(power / 1000).toFixed(2)} kW`;
  }

  return `${power.toFixed(0)} W`;
}

function Dashboard() {
  const { data: energyData, isLoading, isError } = useQuery({
    queryKey: ["current-energy"],
    queryFn: getCurrentEnergy,
    refetchInterval: 10_000,
  });

  const { data: historyData } = useQuery({
    queryKey: ["energy-history", "-24h", "1h"],
    queryFn: () => getEnergyHistory({ start: "-24h", window: "1h" }),
    staleTime: 30_000,
  });

  const devices = energyData?.devices ?? [];

  const activeDevices = devices.filter((device) =>
    ["RUNNING", "ON"].includes(device.state?.toUpperCase() ?? ""),
  ).length;

  const energyTodayKwh =
    (historyData?.records ?? []).reduce(
      (total, record) => total + (record.energy_wh ?? 0),
      0,
    ) / 1000;

  const kpis = [
    {
      title: "Current Power",
      value: isLoading ? "Loading..." : formatPower(energyData?.total_power_w),
      description: "Live household consumption",
      icon: Zap,
      accent: "text-green-400",
      iconBackground: "bg-green-400/10",
      border: "border-green-400/20",
    },
    {
      title: "Energy Today",
      value: `${energyTodayKwh.toFixed(2)} kWh`,
      description: "Energy in available 24-hour records",
      icon: BatteryCharging,
      accent: "text-cyan-400",
      iconBackground: "bg-cyan-400/10",
      border: "border-cyan-400/20",
    },
    {
      title: "Connected Devices",
      value: isLoading ? "Loading..." : `${energyData?.device_count ?? devices.length}`,
      description: `${activeDevices} currently active`,
      icon: Cpu,
      accent: "text-purple-400",
      iconBackground: "bg-purple-400/10",
      border: "border-purple-400/20",
    },
  ];

  return (
    <main className="min-h-screen space-y-6 bg-[#080B10] p-4 text-slate-100 sm:p-6">
      {/* Dashboard heading */}
      <section className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <div className="mb-2 flex items-center gap-2">
            <span className="h-2 w-2 rounded-full bg-green-400 shadow-[0_0_10px_#4ADE80]" />
            <span className="text-xs font-medium uppercase tracking-[0.18em] text-green-400">
              Smart energy monitoring
            </span>
          </div>

          <h1 className="text-2xl font-semibold tracking-tight text-white sm:text-3xl">
            Energy Dashboard
          </h1>

          <p className="mt-1 text-sm text-slate-400">
            Monitor your home energy usage and discover ways to save.
          </p>
        </div>

        <div className="flex items-center gap-2 self-start rounded-xl border border-green-400/20 bg-green-400/5 px-3 py-2 sm:self-auto">
          <Activity size={16} className="text-green-400" />
          <span className="text-xs font-medium text-green-300">
            {isError ? "Connection issue" : "Monitoring system"}
          </span>
        </div>
      </section>

      {/* KPI cards */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;

          return (
            <article
              key={kpi.title}
              className={`rounded-2xl border ${kpi.border} bg-[#151E2E] p-5 transition hover:bg-[#192438]`}
            >
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-slate-400">{kpi.title}</p>
                  <p className="mt-3 text-2xl font-semibold tracking-tight text-white">
                    {kpi.value}
                  </p>
                  <p className="mt-2 text-xs text-slate-500">
                    {kpi.description}
                  </p>
                </div>

                <div className={`rounded-xl p-3 ${kpi.iconBackground}`}>
                  <Icon size={21} className={kpi.accent} />
                </div>
              </div>
            </article>
          );
        })}
      </section>

      {/* AI Energy Forecast */}
      <section className="grid grid-cols-1 gap-5">
        <EnergyForecastCard />
      </section>

      {/* Analytics and smart home overview */}
      <section className="grid grid-cols-1 items-stretch gap-5 xl:grid-cols-2">
        <EnergyHistoryChart />
        <SmartHomeOverview />
      </section>

      {/* Device consumption and AI assistant */}
      <section className="grid grid-cols-1 items-stretch gap-5 xl:grid-cols-2">
        <DeviceConsumptionChart />
        <AIEnergyAssistant />
      </section>
    </main>
  );
}

export default Dashboard;
