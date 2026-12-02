
import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getEnergyHistory } from "../../services/api/energy";

const DEVICE_COLORS = [
  "#38BDF8",
  "#A78BFA",
  "#4ADE80",
  "#60A5FA",
  "#FBBF24",
];

function formatDeviceName(deviceType: string | null, deviceId: string) {
  const name = deviceType ?? deviceId;

  return name
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function DeviceConsumptionChart() {
  const {
    data,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["device-energy-comparison", "-24h", "1h"],
    queryFn: () =>
      getEnergyHistory({
        start: "-24h",
        window: "1h",
      }),
    staleTime: 30_000,
  });

  const deviceData = useMemo(() => {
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

    const devices = Array.from(totals.entries())
      .map(([deviceId, device]) => ({
        deviceId,
        name: device.name,
        energyKwh: Number((device.energyWh / 1000).toFixed(3)),
      }))
      .sort((a, b) => b.energyKwh - a.energyKwh);

    const totalKwh = devices.reduce(
      (total, device) => total + device.energyKwh,
      0
    );

    return devices.map((device, index) => ({
      ...device,
      percentage:
        totalKwh > 0
          ? (device.energyKwh / totalKwh) * 100
          : 0,
      color: DEVICE_COLORS[index % DEVICE_COLORS.length],
    }));
  }, [data]);

  const highestConsumer = deviceData[0];

  return (
    <section className="rounded-2xl border border-white/[0.06] bg-[#151E2E] p-5 sm:p-6">
      <div className="mb-5 flex items-start justify-between gap-3">
        <div>
          <h2 className="font-semibold text-white">
            Device Consumption
          </h2>
          <p className="mt-1 text-xs text-slate-400">
            Appliance energy comparison · Last 24 hours
          </p>
        </div>

        <div className="rounded-xl bg-violet-400/10 p-2.5">
          <span className="text-lg text-violet-400">▥</span>
        </div>
      </div>

      {isLoading && (
        <div className="flex h-56 items-center justify-center text-sm text-slate-400">
          Loading device consumption...
        </div>
      )}

      {isError && (
        <div className="flex h-56 items-center justify-center text-sm text-red-400">
          Unable to load device energy data.
        </div>
      )}

      {!isLoading && !isError && deviceData.length === 0 && (
        <div className="flex h-56 items-center justify-center text-sm text-slate-400">
          No historical device records available.
        </div>
      )}

      {!isLoading && !isError && deviceData.length > 0 && (
        <>
          {highestConsumer && (
            <div className="mb-5 rounded-xl border border-violet-400/10 bg-violet-400/[0.05] p-3">
              <p className="text-xs text-slate-400">
                Highest-consuming appliance
              </p>

              <div className="mt-1 flex items-center justify-between gap-2">
                <p className="text-sm font-semibold text-white">
                  {highestConsumer.name}
                </p>

                <p className="text-sm font-bold text-violet-400">
                  {highestConsumer.energyKwh.toFixed(2)} kWh
                </p>
              </div>
            </div>
          )}

          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={deviceData}
                layout="vertical"
                margin={{
                  top: 4,
                  right: 12,
                  left: 8,
                  bottom: 4,
                }}
              >
                <CartesianGrid
                  stroke="#263449"
                  strokeDasharray="3 3"
                  horizontal={false}
                />

                <XAxis
                  type="number"
                  stroke="#64748b"
                  tick={{ fill: "#94a3b8", fontSize: 10 }}
                  tickLine={false}
                  axisLine={false}
                  unit=" kWh"
                />

                <YAxis
                  type="category"
                  dataKey="name"
                  stroke="#64748b"
                  tick={{ fill: "#cbd5e1", fontSize: 11 }}
                  tickLine={false}
                  axisLine={false}
                  width={105}
                />

                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.03)" }}
                  contentStyle={{
                    backgroundColor: "#0f172a",
                    border: "1px solid #334155",
                    borderRadius: "10px",
                    color: "#fff",
                  }}
                  formatter={(value) => [
                    `${Number(value).toFixed(3)} kWh`,
                    "Energy consumed",
                  ]}
                />

                <Bar
                  dataKey="energyKwh"
                  name="Energy"
                  radius={[0, 5, 5, 0]}
                  barSize={20}
                >
                  {deviceData.map((device) => (
                    <Cell
                      key={device.deviceId}
                      fill={device.color}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="mt-4 space-y-3 border-t border-white/[0.06] pt-4">
            {deviceData.map((device) => (
              <div key={device.deviceId}>
                <div className="mb-1.5 flex items-center justify-between gap-3">
                  <div className="flex min-w-0 items-center gap-2">
                    <span
                      className="h-2 w-2 shrink-0 rounded-full"
                      style={{ backgroundColor: device.color }}
                    />
                    <span className="truncate text-xs text-slate-400">
                      {device.name}
                    </span>
                  </div>

                  <div className="shrink-0 text-right">
                    <span className="text-xs font-medium text-white">
                      {device.energyKwh.toFixed(2)} kWh
                    </span>
                    <span className="ml-2 text-[10px] text-slate-500">
                      {device.percentage.toFixed(1)}%
                    </span>
                  </div>
                </div>

                <div className="h-1.5 overflow-hidden rounded-full bg-slate-800">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${device.percentage}%`,
                      backgroundColor: device.color,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

export default DeviceConsumptionChart;
