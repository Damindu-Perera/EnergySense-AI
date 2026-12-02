
import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";

import {
  Activity,
  AlertTriangle,
  ArrowDownRight,
  BrainCircuit,
  CheckCircle2,
  Lightbulb,
  TrendingUp,
  Zap,
} from "lucide-react";

import { getEnergyHistory } from "../../services/api/energy";

function formatDeviceName(deviceType: string | null, deviceId: string) {
  return (deviceType ?? deviceId)
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function AIEnergyAssistant() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["ai-energy-analysis", "-24h", "1h"],
    queryFn: () =>
      getEnergyHistory({
        start: "-24h",
        window: "1h",
      }),
    staleTime: 30_000,
  });

  const analysis = useMemo(() => {
    const totals = new Map<
      string,
      { name: string; energyWh: number }
    >();

    for (const record of data?.records ?? []) {
      const existing = totals.get(record.device_id);

      totals.set(record.device_id, {
        name: formatDeviceName(
          record.device_type,
          record.device_id
        ),
        energyWh:
          (existing?.energyWh ?? 0) + record.energy_wh,
      });
    }

    const devices = Array.from(totals.values())
      .map((device) => ({
        ...device,
        energyKwh: device.energyWh / 1000,
      }))
      .sort((a, b) => b.energyKwh - a.energyKwh);

    const totalKwh = devices.reduce(
      (total, device) => total + device.energyKwh,
      0
    );

    const highestConsumer = devices[0];

    return {
      devices,
      totalKwh,
      highestConsumer,
      highestPercentage:
        highestConsumer && totalKwh > 0
          ? (highestConsumer.energyKwh / totalKwh) * 100
          : 0,
    };
  }, [data]);

  const recommendation = useMemo(() => {
    const highest = analysis.highestConsumer;

    if (!highest || analysis.totalKwh <= 0) {
      return null;
    }

    const name = highest.name.toLowerCase();

    if (name.includes("washing")) {
      return {
        title: "Review washing machine usage",
        description:
          "Your washing machine has the highest recorded energy consumption. Consider running full loads and using eco programmes where suitable.",
      };
    }

    if (name.includes("heater")) {
      return {
        title: "Review water heating settings",
        description:
          "Your water heater is the highest recorded consumer. Check its temperature settings and heating schedule to avoid unnecessary operation.",
      };
    }

    if (name.includes("hvac")) {
      return {
        title: "Review HVAC operation",
        description:
          "Your HVAC system is the highest recorded consumer. Check temperature settings, operating schedules and filter condition.",
      };
    }

    if (name.includes("lighting")) {
      return {
        title: "Review lighting usage",
        description:
          "Lighting has the highest recorded consumption. Consider switching off unused lights and using efficient LED lighting.",
      };
    }

    return {
      title: "Review refrigerator efficiency",
      description:
        "Your refrigerator has the highest recorded consumption. Check door seals, ventilation and temperature settings.",
    };
  }, [analysis]);

  return (
    <section className="rounded-2xl border border-white/[0.06] bg-[#151E2E] p-5 sm:p-6">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-amber-400/10 p-2.5">
            <BrainCircuit className="h-5 w-5 text-amber-400" />
          </div>

          <div>
            <h2 className="font-semibold text-white">
              AI Energy Assistant
            </h2>

            <p className="mt-1 text-xs text-slate-400">
              Consumption analysis and recommendations
            </p>
          </div>
        </div>

        <span className="rounded-full border border-amber-400/10 bg-amber-400/5 px-2.5 py-1 text-[10px] font-medium text-amber-400">
          Smart insights
        </span>
      </div>

      {isLoading && (
        <div className="flex h-40 items-center justify-center text-sm text-slate-400">
          Analysing historical energy data...
        </div>
      )}

      {isError && (
        <div className="flex items-center gap-3 rounded-xl border border-red-400/10 bg-red-400/5 p-4">
          <AlertTriangle className="h-5 w-5 text-red-400" />
          <p className="text-sm text-red-400">
            Unable to retrieve energy data for analysis.
          </p>
        </div>
      )}

      {!isLoading && !isError && analysis.totalKwh <= 0 && (
        <p className="py-8 text-center text-sm text-slate-400">
          Not enough historical data to generate insights.
        </p>
      )}

      {!isLoading && !isError && analysis.totalKwh > 0 && (
        <div className="space-y-4">
          {/* Energy Summary */}
          <div className="grid grid-cols-2 gap-3">
            <div className="rounded-xl border border-white/[0.05] bg-[#0F1725] p-3">
              <div className="flex items-center gap-2 text-slate-400">
                <Zap className="h-4 w-4 text-amber-400" />
                <span className="text-xs">Recorded energy</span>
              </div>

              <p className="mt-2 text-xl font-bold text-white">
                {analysis.totalKwh.toFixed(2)}{" "}
                <span className="text-xs font-normal text-slate-400">
                  kWh
                </span>
              </p>

              <p className="mt-1 text-[10px] text-slate-500">
                Last 24 hours · Available records
              </p>
            </div>

            <div className="rounded-xl border border-white/[0.05] bg-[#0F1725] p-3">
              <div className="flex items-center gap-2 text-slate-400">
                <TrendingUp className="h-4 w-4 text-violet-400" />
                <span className="text-xs">Top consumer</span>
              </div>

              <p className="mt-2 truncate text-base font-bold text-white">
                {analysis.highestConsumer?.name ?? "N/A"}
              </p>

              <p className="mt-1 text-[10px] text-slate-500">
                {analysis.highestPercentage.toFixed(1)}% of recorded energy
              </p>
            </div>
          </div>

          {/* Recommendation */}
          {recommendation && (
            <div className="rounded-xl border border-amber-400/10 bg-amber-400/[0.04] p-4">
              <div className="flex items-start gap-3">
                <div className="rounded-lg bg-amber-400/10 p-2">
                  <Lightbulb className="h-4 w-4 text-amber-400" />
                </div>

                <div className="min-w-0">
                  <p className="text-sm font-semibold text-amber-300">
                    {recommendation.title}
                  </p>

                  <p className="mt-2 text-xs leading-5 text-slate-400">
                    {recommendation.description}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Device Analysis */}
          <div>
            <p className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
              Appliance analysis
            </p>

            <div className="space-y-3">
              {analysis.devices.map((device, index) => {
                const percentage =
                  analysis.totalKwh > 0
                    ? (device.energyKwh / analysis.totalKwh) * 100
                    : 0;

                return (
                  <div key={device.name}>
                    <div className="mb-1.5 flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        {index === 0 ? (
                          <TrendingUp className="h-3.5 w-3.5 text-amber-400" />
                        ) : (
                          <Activity className="h-3.5 w-3.5 text-slate-500" />
                        )}

                        <span className="text-xs text-slate-300">
                          {device.name}
                        </span>
                      </div>

                      <span className="text-xs font-medium text-white">
                        {device.energyKwh.toFixed(2)} kWh
                      </span>
                    </div>

                    <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                      <div
                        className={`h-full rounded-full ${
                          index === 0
                            ? "bg-amber-400"
                            : "bg-sky-400"
                        }`}
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Analysis Note */}
          <div className="flex items-start gap-2 border-t border-white/[0.06] pt-3">
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-green-400" />

            <p className="text-[10px] leading-5 text-slate-500">
              Insights are generated using rule-based analysis of recorded
              energy consumption. They are not yet produced by a trained
              machine learning model.
            </p>
          </div>

          <div className="flex items-center gap-2 text-[10px] text-slate-500">
            <ArrowDownRight className="h-3.5 w-3.5 text-green-400" />
            Recommendations are based on recorded usage, not verified savings.
          </div>
        </div>
      )}
    </section>
  );
}

export default AIEnergyAssistant;
