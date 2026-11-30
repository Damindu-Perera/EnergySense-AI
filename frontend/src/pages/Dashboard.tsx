
import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import {
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  BatteryCharging,
  Cpu,
  Gauge,
  Zap,
} from 'lucide-react'

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

import { getCurrentEnergy } from '../services/api/energy'

// ─────────────────────────────────────────────
// MOCK CHART DATA (for future analytics API)
// ─────────────────────────────────────────────

const hourlyData = [
  { time: '00:00', usage: 1.2 },
  { time: '02:00', usage: 0.9 },
  { time: '04:00', usage: 0.7 },
  { time: '06:00', usage: 1.1 },
  { time: '08:00', usage: 2.4 },
  { time: '10:00', usage: 3.1 },
  { time: '12:00', usage: 2.8 },
  { time: '14:00', usage: 3.5 },
  { time: '16:00', usage: 4.2 },
  { time: '18:00', usage: 5.1 },
  { time: '20:00', usage: 3.8 },
  { time: '22:00', usage: 2.1 },
]

const weeklyData = [
  { time: 'Mon', usage: 21.4 },
  { time: 'Tue', usage: 24.8 },
  { time: 'Wed', usage: 19.7 },
  { time: 'Thu', usage: 26.2 },
  { time: 'Fri', usage: 28.5 },
  { time: 'Sat', usage: 32.1 },
  { time: 'Sun', usage: 23.6 },
]

const monthlyData = [
  { time: 'Week 1', usage: 168 },
  { time: 'Week 2', usage: 182 },
  { time: 'Week 3', usage: 155 },
  { time: 'Week 4', usage: 194 },
]

// ─────────────────────────────────────────────
// MOCK ALERT DATA
// ─────────────────────────────────────────────

const alerts = [
  {
    title: 'High energy consumption detected',
    description: 'HVAC system exceeded its normal consumption range.',
    time: '12 minutes ago',
    severity: 'Warning',
  },
  {
    title: 'Energy efficiency recommendation',
    description: 'Peak consumption is expected between 18:00–20:00.',
    time: '35 minutes ago',
    severity: 'Info',
  },
  {
    title: 'Device connection restored',
    description: 'Smart meter connection is operating normally.',
    time: '1 hour ago',
    severity: 'Success',
  },
]

// ─────────────────────────────────────────────
// DEVICE DISPLAY HELPERS
// ─────────────────────────────────────────────

function formatDeviceName(deviceType: string | null, deviceId: string) {
  if (!deviceType) {
    return deviceId
  }

  return deviceType
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

function formatDeviceLocation(deviceType: string | null) {
  const locations: Record<string, string> = {
    hvac: 'Living Area',
    heater: 'Utility Room',
    fridge: 'Kitchen',
    refrigerator: 'Kitchen',
    light: 'Main Floor',
    lighting: 'Main Floor',
    washer: 'Laundry Area',
  }

  return locations[deviceType?.toLowerCase() ?? ''] ?? 'Unknown Location'
}

function formatPower(powerW: number | null) {
  if (powerW === null) {
    return 'N/A'
  }

  if (powerW >= 1000) {
    return `${(powerW / 1000).toFixed(2)} kW`
  }

  return `${powerW.toFixed(2)} W`
}

// ─────────────────────────────────────────────
// DEVICE STATUS HELPERS
// ─────────────────────────────────────────────

function formatOperatingMode(mode: string | null | undefined) {
  const modes: Record<string, string> = {
    HVAC_ACTIVE: 'HVAC Active',
    HVAC_IDLE: 'HVAC Idle',
    WATER_HEATING: 'Water Heating',
    HEATER_IDLE: 'Heater Idle',
    COMPRESSOR_CYCLE: 'Compressor Cycle',
    COMPRESSOR_IDLE: 'Compressor Idle',
    LIGHTING: 'Lighting',
    LIGHTS_OFF: 'Lights Off',
    HEATING: 'Heating',
    WASHING: 'Washing',
    RINSING: 'Rinsing',
    SPINNING: 'Spinning',
    IDLE: 'Idle',
    UNKNOWN: 'Status Unknown',
  }

  const normalizedMode = (mode ?? 'UNKNOWN').toUpperCase()
  return modes[normalizedMode] ?? normalizedMode
}

function normalizeDeviceState(state: string | null | undefined) {
  return (state ?? 'UNKNOWN').toUpperCase()
}

function isDeviceActive(state: string | null | undefined) {
  return ['RUNNING', 'ON'].includes(normalizeDeviceState(state))
}

function formatDeviceState(state: string | null | undefined) {
  const states: Record<string, string> = {
    RUNNING: 'Running',
    ON: 'On',
    STANDBY: 'Standby',
    OFF: 'Off',
    UNKNOWN: 'Unknown',
  }

  const normalizedState = normalizeDeviceState(state)
  return states[normalizedState] ?? normalizedState
}

// ─────────────────────────────────────────────
// DASHBOARD
// ─────────────────────────────────────────────

function Dashboard() {
  const [timeRange, setTimeRange] = useState<'24H' | '7D' | '30D'>('24H')

  const {
    data: energyData,
    isLoading,
    isError,
    error,
    isFetching,
  } = useQuery({
    queryKey: ['current-energy'],
    queryFn: getCurrentEnergy,
  })

  const chartData =
    timeRange === '24H'
      ? hourlyData
      : timeRange === '7D'
        ? weeklyData
        : monthlyData

  const chartUnit = timeRange === '24H' ? 'kW' : 'kWh'

  const chartDescription =
    timeRange === '24H'
      ? "Today's power usage throughout the day"
      : timeRange === '7D'
        ? 'Daily energy consumption this week'
        : 'Weekly energy consumption this month'

  // ─────────────────────────────────────────────
  // LIVE KPI DATA
  // ─────────────────────────────────────────────

  const currentPowerKw = energyData
    ? (energyData.total_power_w / 1000).toFixed(2)
    : '0.00'

  const metrics = [
    {
      title: 'Current Power',
      value: currentPowerKw,
      unit: 'kW',
      change: isFetching ? 'Updating' : 'Live',
      description: 'real-time consumption',
      positive: true,
      icon: Zap,
      iconColor: 'text-green-400',
      iconBg: 'bg-green-500/10',
    },
    {
      title: 'Energy Today',
      value: '24.8',
      unit: 'kWh',
      change: '-12.5%',
      description: 'vs. yesterday',
      positive: true,
      icon: BatteryCharging,
      iconColor: 'text-blue-400',
      iconBg: 'bg-blue-500/10',
    },
    {
      title: 'Monthly Cost',
      value: '€86.40',
      unit: '',
      change: '-6.3%',
      description: 'vs. last month',
      positive: true,
      icon: Activity,
      iconColor: 'text-purple-400',
      iconBg: 'bg-purple-500/10',
    },
    {
      title: 'Efficiency Score',
      value: '87',
      unit: '/100',
      change: '+4.1%',
      description: 'vs. last week',
      positive: true,
      icon: Gauge,
      iconColor: 'text-orange-400',
      iconBg: 'bg-orange-500/10',
    },
  ]

  const devices = energyData?.devices ?? []

  // ─────────────────────────────────────────────
  // RENDER
  // ─────────────────────────────────────────────

  return (
    <div className="space-y-8">
      {/* Page Heading */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">
            Dashboard Overview
          </h1>

          <p className="mt-1 text-sm text-slate-400">
            Monitor your energy consumption and system performance.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-900 px-3 py-2">
          <span
            className={`h-2 w-2 animate-pulse rounded-full ${
              isError ? 'bg-red-400' : 'bg-green-400'
            }`}
          />

          <span className="text-sm text-slate-300">
            {isError ? 'Backend connection error' : 'Live energy data'}
          </span>
        </div>
      </div>

      {/* API Loading / Error State */}
      {isLoading && (
        <div className="rounded-xl border border-slate-800 bg-slate-900 p-4 text-sm text-slate-400">
          Loading real-time energy data...
        </div>
      )}

      {isError && (
        <div className="rounded-xl border border-red-500/20 bg-red-500/5 p-4 text-sm text-red-400">
          <p className="font-medium">Unable to load energy data</p>
          <p className="mt-1">
            {error instanceof Error
              ? error.message
              : 'Please check that the backend API is running.'}
          </p>
        </div>
      )}

      {/* KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => {
          const Icon = metric.icon
          const TrendIcon = metric.positive ? ArrowDownRight : ArrowUpRight

          return (
            <div
              key={metric.title}
              className="rounded-xl border border-slate-800 bg-slate-900 p-5 transition hover:border-slate-700"
            >
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm text-slate-400">{metric.title}</p>

                  <div className="mt-3 flex items-baseline gap-1">
                    <span className="text-2xl font-bold text-white">
                      {metric.value}
                    </span>

                    <span className="text-sm text-slate-400">
                      {metric.unit}
                    </span>
                  </div>
                </div>

                <div className={`rounded-lg p-3 ${metric.iconBg}`}>
                  <Icon className={`h-5 w-5 ${metric.iconColor}`} />
                </div>
              </div>

              <div className="mt-4 flex items-center gap-2">
                <span
                  className={`flex items-center text-sm font-medium ${
                    metric.positive ? 'text-green-400' : 'text-red-400'
                  }`}
                >
                  <TrendIcon className="h-4 w-4" />
                  {metric.change}
                </span>

                <span className="text-xs text-slate-500">
                  {metric.description}
                </span>
              </div>
            </div>
          )
        })}
      </div>

      {/* Energy Consumption Chart */}
      <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
        {/* Chart Header */}
        <div className="mb-6 flex flex-col justify-between gap-4 lg:flex-row lg:items-center">
          <div>
            <h2 className="text-lg font-semibold text-white">
              Energy Consumption
            </h2>

            <p className="mt-1 text-sm text-slate-400">
              {chartDescription}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {/* Time Range Filters */}
            <div className="flex rounded-lg border border-slate-800 bg-slate-950 p-1">
              {(['24H', '7D', '30D'] as const).map((range) => (
                <button
                  key={range}
                  onClick={() => setTimeRange(range)}
                  className={`rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    timeRange === range
                      ? 'bg-green-500/10 text-green-400'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  {range}
                </button>
              ))}
            </div>

            {/* Chart Legend */}
            <div className="flex items-center gap-2">
              <span className="h-2.5 w-2.5 rounded-full bg-green-400" />

              <span className="text-sm text-slate-400">
                Energy consumption ({chartUnit})
              </span>
            </div>
          </div>
        </div>

        {/* Chart */}
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart
              data={chartData}
              margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
            >
              <defs>
                <linearGradient
                  id="energyGradient"
                  x1="0"
                  y1="0"
                  x2="0"
                  y2="1"
                >
                  <stop offset="0%" stopColor="#4ade80" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#4ade80" stopOpacity={0} />
                </linearGradient>
              </defs>

              <CartesianGrid
                stroke="#1e293b"
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis
                dataKey="time"
                stroke="#64748b"
                tick={{ fill: '#94a3b8', fontSize: 12 }}
                tickLine={false}
                axisLine={false}
              />

              <YAxis
                stroke="#64748b"
                tick={{ fill: '#94a3b8', fontSize: 12 }}
                tickLine={false}
                axisLine={false}
                width={55}
                unit={` ${chartUnit}`}
              />

              <Tooltip
                contentStyle={{
                  backgroundColor: '#0f172a',
                  border: '1px solid #334155',
                  borderRadius: '8px',
                  color: '#fff',
                }}
                labelStyle={{ color: '#94a3b8' }}
                formatter={(value) => [`${value} ${chartUnit}`, 'Consumption']}
              />

              <Area
                type="monotone"
                dataKey="usage"
                stroke="#4ade80"
                strokeWidth={2.5}
                fill="url(#energyGradient)"
                activeDot={{
                  r: 5,
                  fill: '#4ade80',
                  stroke: '#0f172a',
                  strokeWidth: 2,
                }}
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Bottom Grid */}
      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        {/* Device Monitoring */}
        <div className="rounded-xl border border-slate-800 bg-slate-900">
          <div className="flex items-center justify-between border-b border-slate-800 p-5">
            <div>
              <h2 className="font-semibold text-white">Device Monitoring</h2>

              <p className="mt-1 text-sm text-slate-400">
                {energyData
                  ? `${energyData.device_count} connected devices · ${energyData.active_device_count} active`
                  : 'Connected energy devices'}
              </p>
            </div>

            <Cpu className="h-5 w-5 text-slate-400" />
          </div>

          <div className="divide-y divide-slate-800">
            {isLoading && (
              <div className="p-4 text-sm text-slate-400">
                Loading devices...
              </div>
            )}

            {!isLoading && devices.length === 0 && (
              <div className="p-4 text-sm text-slate-400">
                No devices found.
              </div>
            )}

            {devices.map((device) => {
              const isActive = isDeviceActive(device.state)

              const statusColor = isActive
                ? 'text-green-400'
                : normalizeDeviceState(device.state) === 'UNKNOWN'
                  ? 'text-yellow-400'
                  : 'text-slate-400'

              const statusDot = isActive
                ? 'bg-green-400'
                : normalizeDeviceState(device.state) === 'UNKNOWN'
                  ? 'bg-yellow-400'
                  : 'bg-slate-500'

              return (
                <div
                  key={device.device_id}
                  className="flex items-center justify-between gap-4 p-4"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <div className="rounded-lg bg-slate-800 p-2">
                      <Cpu className="h-4 w-4 text-slate-400" />
                    </div>

                    <div className="min-w-0">
                      <p className="text-sm font-medium text-white">
                        {formatDeviceName(
                          device.device_type,
                          device.device_id,
                        )}
                      </p>

                      <p className="mt-1 text-xs text-slate-500">
                        {device.device_id} ·{' '}
                        {formatDeviceLocation(device.device_type)}
                      </p>

                      <p className={`mt-1 text-xs font-medium ${statusColor}`}>
                        {formatOperatingMode(device.operating_mode)}
                      </p>
                    </div>
                  </div>

                  <div className="shrink-0 text-right">
                    <p className="text-sm font-medium text-white">
                      {formatPower(device.power_w)}
                    </p>

                    <div className="mt-1 flex items-center justify-end gap-1.5">
                      <span
                        className={`h-1.5 w-1.5 rounded-full ${statusDot}`}
                      />

                      <span className={`text-xs ${statusColor}`}>
                        {formatDeviceState(device.state)}
                      </span>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* Recent Alerts */}
        <div className="rounded-xl border border-slate-800 bg-slate-900">
          <div className="border-b border-slate-800 p-5">
            <h2 className="font-semibold text-white">Recent Alerts</h2>

            <p className="mt-1 text-sm text-slate-400">
              System notifications and insights
            </p>
          </div>

          <div className="divide-y divide-slate-800">
            {alerts.map((alert) => (
              <div key={alert.title} className="p-4">
                <div className="flex items-start gap-3">
                  <div
                    className={`mt-1 h-2 w-2 ${
                      alert.severity === 'Warning'
                        ? 'bg-orange-400'
                        : alert.severity === 'Success'
                          ? 'bg-green-400'
                          : 'bg-blue-400'
                    } rounded-full`}
                  />

                  <div className="min-w-0 flex-1">
                    <p className="text-sm font-medium text-white">
                      {alert.title}
                    </p>

                    <p className="mt-1 text-sm text-slate-400">
                      {alert.description}
                    </p>

                    <p className="mt-2 text-xs text-slate-500">
                      {alert.time}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* AI Insight */}
      <div className="rounded-xl border border-green-500/20 bg-gradient-to-r from-green-500/5 to-transparent p-6">
        <div className="flex items-start gap-4">
          <div className="rounded-xl bg-green-500/10 p-3">
            <Activity className="h-6 w-6 text-green-400" />
          </div>

          <div>
            <h2 className="font-semibold text-green-400">AI Energy Insight</h2>

            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-300">
              Based on your current consumption patterns, shifting high-energy
              appliances away from the evening peak could reduce your estimated
              energy costs by approximately 8–12%. This is a simulated insight
              and will later be generated by our analytics engine.
            </p>

            <div className="mt-4 flex flex-wrap gap-3">
              <div className="rounded-lg border border-slate-800 bg-slate-900 px-4 py-2">
                <p className="text-xs text-slate-500">
                  Potential monthly savings
                </p>

                <p className="mt-1 text-lg font-bold text-green-400">
                  €12.40
                </p>
              </div>

              <div className="rounded-lg border border-slate-800 bg-slate-900 px-4 py-2">
                <p className="text-xs text-slate-500">
                  Estimated efficiency improvement
                </p>

                <p className="mt-1 text-lg font-bold text-white">8–12%</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
