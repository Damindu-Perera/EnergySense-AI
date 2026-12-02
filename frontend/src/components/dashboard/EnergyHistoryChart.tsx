
import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getEnergyHistory } from "../../services/api/energy";
import type {
  EnergyHistoryStart,
  EnergyHistoryWindow,
} from "../../types/energy";

type TimeRange = "24H" | "7D" | "30D";

const rangeConfig: Record<
  TimeRange,
  { start: EnergyHistoryStart; window: EnergyHistoryWindow }
> = {
  "24H": { start: "-24h", window: "1h" },
  "7D": { start: "-7d", window: "1d" },
  "30D": { start: "-30d", window: "1d" },
};

function formatTime(timestamp: string, range: TimeRange) {
  const date = new Date(timestamp);

  if (range === "24H") {
    return date.toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  return date.toLocaleDateString([], {
    day: "numeric",
    month: "short",
  });
}

function EnergyHistoryChart() {
  const [timeRange, setTimeRange] = useState<TimeRange>("24H");

  const config = rangeConfig[timeRange];

  const {
    data,
    isLoading,
    isError,
    error,
    isFetching,
  } = useQuery({
    queryKey: ["energy-history", config.start, config.window],
    queryFn: () =>
      getEnergyHistory({
        start: config.start,
        window: config.window,
      }),
    staleTime: 30_000,
  });

  // Combine energy records from all devices at each timestamp.
  const chartData = useMemo(() => {
    const totals = new Map<string, number>();

    for (const record of data?.records ?? []) {
      const currentTotal = totals.get(record.time) ?? 0;

      totals.set(
        record.time,
        currentTotal + record.energy_wh
      );
    }

    return Array.from(totals.entries())
      .sort(([timeA], [timeB]) =>
        new Date(timeA).getTime() - new Date(timeB).getTime()
      )
      .map(([time, energyWh]) => ({
        time,
        label: formatTime(time, timeRange),
        usage: Number((energyWh / 1000).toFixed(3)),
      }));
  }, [data, timeRange]);

  const description =
    timeRange === "24H"
      ? "Hourly household energy consumption"
      : timeRange === "7D"
        ? "Daily household energy consumption over the last 7 days"
        : "Daily household energy consumption over the last 30 days";

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
      <div className="mb-6 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
        <div>
          <h2 className="text-lg font-semibold text-white">
            Energy Consumption
          </h2>

          <p className="mt-1 text-sm text-slate-400">
            {description}
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="flex rounded-lg border border-slate-800 bg-slate-950 p-1">
            {(["24H", "7D", "30D"] as const).map((range) => (
              <button
                key={range}
                onClick={() => setTimeRange(range)}
                className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                  timeRange === range
                    ? "bg-green-500/10 text-green-400"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                {range}
              </button>
            ))}
          </div>

          {isFetching && (
            <span className="text-xs text-slate-500">
              Updating...
            </span>
          )}
        </div>
      </div>

      {isLoading && (
        <div className="flex h-72 items-center justify-center text-sm text-slate-400">
          Loading historical energy data...
        </div>
      )}

      {isError && (
        <div className="flex h-72 flex-col items-center justify-center text-center">
          <p className="text-sm font-medium text-red-400">
            Unable to load historical energy data
          </p>

          <p className="mt-2 text-xs text-slate-500">
            {error instanceof Error
              ? error.message
              : "Please check your backend connection."}
          </p>
        </div>
      )}

      {!isLoading && !isError && chartData.length === 0 && (
        <div className="flex h-72 items-center justify-center text-sm text-slate-400">
          No historical energy records available for this period.
        </div>
      )}

      {!isLoading && !isError && chartData.length > 0 && (
        <>
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={chartData}
                margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
              >
                <defs>
                  <linearGradient
                    id="historicalEnergyGradient"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop
                      offset="0%"
                      stopColor="#4ade80"
                      stopOpacity={0.3}
                    />
                    <stop
                      offset="95%"
                      stopColor="#4ade80"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  stroke="#1e293b"
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis
                  dataKey="label"
                  stroke="#64748b"
                  tick={{ fill: "#94a3b8", fontSize: 12 }}
                  tickLine={false}
                  axisLine={false}
                />

                <YAxis
                  stroke="#64748b"
                  tick={{ fill: "#94a3b8", fontSize: 12 }}
                  tickLine={false}
                  axisLine={false}
                  width={55}
                  unit=" kWh"
                />

                <Tooltip
                  contentStyle={{
                    backgroundColor: "#0f172a",
                    border: "1px solid #334155",
                    borderRadius: "8px",
                    color: "#fff",
                  }}
                  labelStyle={{ color: "#94a3b8" }}
                  formatter={(value) => [
                    `${Number(value).toFixed(3)} kWh`,
                    "Energy consumed",
                  ]}
                />

                <Area
                  type="monotone"
                  dataKey="usage"
                  name="Energy"
                  stroke="#4ade80"
                  strokeWidth={2.5}
                  fill="url(#historicalEnergyGradient)"
                  activeDot={{
                    r: 5,
                    fill: "#4ade80",
                    stroke: "#0f172a",
                    strokeWidth: 2,
                  }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 flex items-center justify-between border-t border-slate-800 pt-4">
            <span className="text-xs text-slate-500">
              {chartData.length} recorded time intervals
            </span>

            <span className="text-sm font-medium text-green-400">
              Total:{" "}
              {chartData
                .reduce((total, point) => total + point.usage, 0)
                .toFixed(3)}{" "}
              kWh
            </span>
          </div>
        </>
      )}
    </div>
  );
}

export default EnergyHistoryChart;
