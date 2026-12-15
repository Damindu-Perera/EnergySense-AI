
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import ElectricityBillEstimator from "../components/dashboard/ElectricityBillEstimator";
import {
  Activity,
  BrainCircuit,
  CalendarDays,
  Clock3,
  RefreshCw,
  TrendingUp,
  Zap,
} from "lucide-react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getMultiHorizonForecast } from "../services/api/energy";
import type { ForecastHorizon } from "../types/energy";

const horizonOptions: {
  label: string;
  value: ForecastHorizon;
  description: string;
}[] = [
  {
    label: "24 Hours",
    value: "24h",
    description: "Hourly energy forecast",
  },
  {
    label: "7 Days",
    value: "7d",
    description: "Weekly energy forecast",
  },
  {
    label: "30 Days",
    value: "30d",
    description: "Monthly energy forecast",
  },
];

const formatEnergy = (value: number) => `${value.toFixed(2)} kWh`;

function Forecasting() {
  const [horizon, setHorizon] = useState<ForecastHorizon>("24h");

  const {
    data,
    isLoading,
    isError,
    error,
    refetch,
    isFetching,
  } = useQuery({
    queryKey: ["multi-horizon-forecast", horizon],
    queryFn: () => getMultiHorizonForecast(horizon),
    staleTime: 60_000,
    retry: 1,
  });

  const chartData =
    data?.forecasts.map((item) => {
      const date = new Date(item.target_time);

      return {
        timestamp: item.target_time,
        label:
          horizon === "24h"
            ? date.toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              })
            : date.toLocaleDateString([], {
                day: "numeric",
                month: "short",
              }),
        energy: Number(item.predicted_energy_kwh.toFixed(3)),
      };
    }) ?? [];

  return (
    <div className="space-y-6">
      {/* Page introduction */}
      <section className="flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
        <div>
          <div className="mb-2 flex items-center gap-2">
            <BrainCircuit className="h-5 w-5 text-green-400" />
            <span className="text-xs font-semibold uppercase tracking-[0.18em] text-green-400">
              Artificial Intelligence
            </span>
          </div>

          <h1 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
            AI Energy Forecasts
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Explore predicted household energy consumption using
            your machine learning model.
          </p>
        </div>

        <button
          onClick={() => refetch()}
          disabled={isFetching}
          className="flex items-center justify-center gap-2 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-2.5 text-sm font-medium text-slate-300 transition hover:border-green-400/30 hover:text-green-400 disabled:opacity-50"
        >
          <RefreshCw
            className={`h-4 w-4 ${isFetching ? "animate-spin" : ""}`}
          />
          Refresh forecast
        </button>
      </section>

      {/* Forecast period selector */}
      <section className="rounded-2xl border border-white/[0.07] bg-[#101417] p-4 sm:p-5">
        <div className="mb-4 flex items-center gap-2">
          <CalendarDays className="h-4 w-4 text-green-400" />
          <h2 className="text-sm font-semibold text-white">
            Forecast period
          </h2>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          {horizonOptions.map((option) => (
            <button
              key={option.value}
              onClick={() => setHorizon(option.value)}
              className={`rounded-xl border p-4 text-left transition ${
                horizon === option.value
                  ? "border-green-400/40 bg-green-400/[0.08]"
                  : "border-white/[0.07] bg-white/[0.02] hover:border-white/20"
              }`}
            >
              <p
                className={`text-sm font-semibold ${
                  horizon === option.value
                    ? "text-green-400"
                    : "text-white"
                }`}
              >
                {option.label}
              </p>

              <p className="mt-1 text-xs text-slate-500">
                {option.description}
              </p>
            </button>
          ))}
        </div>
      </section>

      {/* Loading state */}
      {isLoading && (
        <div className="rounded-2xl border border-white/[0.07] bg-[#101417] p-12 text-center">
          <RefreshCw className="mx-auto h-7 w-7 animate-spin text-green-400" />
          <p className="mt-4 text-sm text-slate-400">
            Generating your energy forecast...
          </p>
        </div>
      )}

      {/* Error state */}
      {isError && (
        <div className="rounded-2xl border border-red-400/20 bg-red-400/[0.05] p-6">
          <p className="font-semibold text-red-400">
            Unable to load forecast
          </p>

          <p className="mt-2 text-sm text-slate-400">
            {error instanceof Error
              ? error.message
              : "Something went wrong while loading forecast data."}
          </p>

          <button
            onClick={() => refetch()}
            className="mt-4 rounded-lg bg-red-400/10 px-4 py-2 text-sm text-red-300 hover:bg-red-400/20"
          >
            Try again
          </button>
        </div>
      )}

      {/* Forecast results */}
      {data && !isLoading && (
        <>
          {/* Summary cards */}
          <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <SummaryCard
              title="Predicted total energy"
              value={formatEnergy(data.total_predicted_energy_kwh)}
              description={`Across the next ${horizon}`}
              icon={<Zap className="h-5 w-5" />}
            />

            <SummaryCard
              title="Average hourly consumption"
              value={formatEnergy(data.average_hourly_energy_kwh)}
              description="Average predicted usage per hour"
              icon={<Activity className="h-5 w-5" />}
            />

            <SummaryCard
              title="Forecast duration"
              value={`${data.horizon_hours} hours`}
              description="Prediction horizon"
              icon={<Clock3 className="h-5 w-5" />}
            />
          </section>

          {/* Forecast chart */}
          <section className="rounded-2xl border border-white/[0.07] bg-[#101417] p-4 sm:p-6">
            <div className="mb-6 flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Predicted energy consumption
                </h2>

                <p className="mt-1 text-xs text-slate-500">
                  {data.forecast_type} forecast · {data.model}
                </p>
              </div>

              <span className="w-fit rounded-full border border-green-400/20 bg-green-400/[0.08] px-3 py-1 text-xs font-medium text-green-400">
                AI Forecast
              </span>
            </div>

            <div className="h-[320px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={chartData}
                  margin={{
                    top: 10,
                    right: 12,
                    left: 0,
                    bottom: 5,
                  }}
                >
                  <CartesianGrid
                    stroke="#ffffff"
                    strokeOpacity={0.06}
                    vertical={false}
                  />

                  <XAxis
                    dataKey="label"
                    stroke="#64748b"
                    tick={{ fill: "#64748b", fontSize: 11 }}
                    tickLine={false}
                    axisLine={false}
                    minTickGap={30}
                  />

                  <YAxis
                    stroke="#64748b"
                    tick={{ fill: "#64748b", fontSize: 11 }}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(value) => `${value}`}
                  />

                  <Tooltip
                    contentStyle={{
                      backgroundColor: "#151b1f",
                      border: "1px solid rgba(255,255,255,0.1)",
                      borderRadius: "12px",
                      color: "#fff",
                    }}
                    formatter={(value) => [
                      `${Number(value).toFixed(3)} kWh`,
                      "Predicted energy",
                    ]}
                    labelFormatter={(_, payload) =>
                      payload?.[0]?.payload?.timestamp
                        ? new Date(
                            payload[0].payload.timestamp
                          ).toLocaleString()
                        : ""
                    }
                  />

                  <Line
                    type="monotone"
                    dataKey="energy"
                    name="Predicted energy"
                    stroke="#4ade80"
                    strokeWidth={2.5}
                    dot={false}
                    activeDot={{
                      r: 5,
                      fill: "#4ade80",
                      stroke: "#101417",
                      strokeWidth: 2,
                    }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>

            <div className="mt-4 flex items-center gap-2 text-xs text-slate-500">
              <span className="h-2 w-2 rounded-full bg-green-400" />
              Predicted energy consumption (kWh)
            </div>
          </section>

          {/* Electricity bill estimator */}
            <ElectricityBillEstimator
            consumptionKwh={data.total_predicted_energy_kwh}
            periodLabel={
                horizon === "24h"
                ? "Next 24 hours"
                : horizon === "7d"
                    ? "Next 7 days"
                    : "Next 30 days"
            }
            />

          {/* Model information */}
          <section className="rounded-2xl border border-green-400/10 bg-gradient-to-br from-green-400/[0.07] to-transparent p-5 sm:p-6">
            <div className="flex items-start gap-3">
              <div className="rounded-xl bg-green-400/10 p-3 text-green-400">
                <BrainCircuit className="h-5 w-5" />
              </div>

              <div>
                <h2 className="font-semibold text-white">
                  Forecast model information
                </h2>

                <p className="mt-2 text-sm leading-6 text-slate-400">
                  This forecast is generated by your trained{" "}
                  {data.model} model using recursive predictions.
                  Future predictions use earlier predicted values
                  as input, so uncertainty can increase over
                  longer forecast periods.
                </p>

                <div className="mt-4 flex flex-wrap gap-3 text-xs text-slate-400">
                  <span className="rounded-lg border border-white/10 px-3 py-2">
                    Model: {data.model}
                  </span>

                  <span className="rounded-lg border border-white/10 px-3 py-2">
                    Type: {data.forecast_type}
                  </span>

                  <span className="rounded-lg border border-white/10 px-3 py-2">
                    Points: {data.forecasts.length}
                  </span>
                </div>
              </div>
            </div>
          </section>
        </>
      )}

      {/* Footer */}
      <div className="flex items-center gap-2 text-xs text-slate-600">
        <TrendingUp className="h-3.5 w-3.5" />
        Predictions are estimates and not guaranteed energy consumption.
      </div>
    </div>
  );
}

function SummaryCard({
  title,
  value,
  description,
  icon,
}: {
  title: string;
  value: string;
  description: string;
  icon: React.ReactNode;
}) {
  return (
    <div className="rounded-2xl border border-white/[0.07] bg-[#101417] p-5 transition hover:border-green-400/20">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-400">{title}</p>

        <div className="rounded-xl bg-green-400/[0.08] p-2.5 text-green-400">
          {icon}
        </div>
      </div>

      <p className="mt-5 text-2xl font-bold tracking-tight text-white">
        {value}
      </p>

      <p className="mt-2 text-xs text-slate-500">
        {description}
      </p>
    </div>
  );
}

export default Forecasting;
