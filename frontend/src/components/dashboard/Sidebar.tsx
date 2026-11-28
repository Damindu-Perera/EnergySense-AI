import { useState } from 'react'
import { NavLink } from 'react-router-dom'

import {
  Activity,
  BarChart3,
  Bell,
  BrainCircuit,
  Cpu,
  LayoutDashboard,
  Lightbulb,
  Menu,
  Settings,
  X,
  Zap,
} from 'lucide-react'

const overviewItems = [
  {
    name: 'Dashboard',
    path: '/',
    icon: LayoutDashboard,
  },
  {
    name: 'Live Monitoring',
    path: '/monitoring',
    icon: Activity,
  },
  {
    name: 'Energy Analytics',
    path: '/analytics',
    icon: BarChart3,
  },
]

const managementItems = [
  {
    name: 'Devices',
    path: '/devices',
    icon: Cpu,
  },
  {
    name: 'AI Forecasts',
    path: '/forecasting',
    icon: BrainCircuit,
  },
  {
    name: 'Alerts',
    path: '/alerts',
    icon: Bell,
  },
  {
    name: 'Recommendations',
    path: '/recommendations',
    icon: Lightbulb,
  },
]

function Sidebar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const closeMobileMenu = () => {
    setMobileMenuOpen(false)
  }

  const navigationLinkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition ${
      isActive
        ? 'bg-green-500/10 text-green-400'
        : 'text-slate-400 hover:bg-slate-800 hover:text-white'
    }`

  const sidebarContent = (
    <>
      {/* Logo */}
      <div className="flex h-20 items-center gap-3 border-b border-slate-800 px-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-green-500/10">
          <Zap className="h-6 w-6 text-green-400" />
        </div>

        <div>
          <h1 className="text-lg font-bold tracking-tight text-white">
            EnergySense
          </h1>

          <p className="text-[10px] font-medium tracking-[0.2em] text-slate-500">
            AI ENERGY PLATFORM
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-8 overflow-y-auto px-4 py-6">
        {/* Overview */}
        <div>
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
            Overview
          </p>

          <div className="space-y-1">
            {overviewItems.map((item) => {
              const Icon = item.icon

              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  end={item.path === '/'}
                  onClick={closeMobileMenu}
                  className={navigationLinkClass}
                >
                  <Icon className="h-5 w-5 shrink-0" />
                  <span>{item.name}</span>
                </NavLink>
              )
            })}
          </div>
        </div>

        {/* Management */}
        <div>
          <p className="mb-3 px-3 text-xs font-semibold uppercase tracking-wider text-slate-500">
            Management
          </p>

          <div className="space-y-1">
            {managementItems.map((item) => {
              const Icon = item.icon

              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  onClick={closeMobileMenu}
                  className={navigationLinkClass}
                >
                  <Icon className="h-5 w-5 shrink-0" />
                  <span>{item.name}</span>
                </NavLink>
              )
            })}
          </div>
        </div>
      </nav>

      {/* System Status */}
      <div className="border-t border-slate-800 p-4">
        <div className="rounded-xl border border-green-500/10 bg-green-500/5 p-4">
          <div className="flex items-center gap-2">
            <span className="h-2 w-2 animate-pulse rounded-full bg-green-400" />

            <span className="text-sm font-medium text-green-400">
              System Status
            </span>
          </div>

          <p className="mt-2 text-xs text-slate-400">
            All systems operational
          </p>
        </div>

        <NavLink
          to="/settings"
          onClick={closeMobileMenu}
          className={({ isActive }) =>
            `mt-4 flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition ${
              isActive
                ? 'bg-green-500/10 text-green-400'
                : 'text-slate-400 hover:bg-slate-800 hover:text-white'
            }`
          }
        >
          <Settings className="h-5 w-5" />
          <span>Settings</span>
        </NavLink>
      </div>
    </>
  )

  return (
    <>
      {/* Mobile Menu Button */}
      <button
        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        className="fixed left-4 top-5 z-[60] flex h-10 w-10 items-center justify-center rounded-lg border border-slate-800 bg-slate-900 text-slate-300 transition hover:bg-slate-800 hover:text-white md:hidden"
        aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
      >
        {mobileMenuOpen ? (
          <X className="h-5 w-5" />
        ) : (
          <Menu className="h-5 w-5" />
        )}
      </button>

      {/* Desktop Sidebar */}
      <aside className="hidden h-screen w-64 shrink-0 flex-col border-r border-slate-800 bg-slate-900 md:flex">
        {sidebarContent}
      </aside>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <button
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm md:hidden"
          onClick={closeMobileMenu}
          aria-label="Close navigation overlay"
        />
      )}

      {/* Mobile Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-72 flex-col border-r border-slate-800 bg-slate-900 transition-transform duration-300 ease-in-out md:hidden ${
          mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        {sidebarContent}
      </aside>
    </>
  )
}

export default Sidebar