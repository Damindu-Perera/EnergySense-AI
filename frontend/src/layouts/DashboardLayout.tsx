import { Outlet, useLocation } from 'react-router-dom'
import { Bell, Search } from 'lucide-react'

import Sidebar from '../components/dashboard/Sidebar'

const pageTitles: Record<string, string> = {
  '/': 'Dashboard',
  '/monitoring': 'Live Monitoring',
  '/analytics': 'Energy Analytics',
  '/devices': 'Devices',
  '/forecasting': 'AI Forecasts',
  '/alerts': 'Alerts',
  '/recommendations': 'Recommendations',
  '/settings': 'Settings',
}

function DashboardLayout() {
  const location = useLocation()

  const currentPage = pageTitles[location.pathname] ?? 'Dashboard'

  const section =
    location.pathname === '/' ||
    location.pathname === '/monitoring' ||
    location.pathname === '/analytics'
      ? 'Overview'
      : location.pathname === '/settings'
        ? 'System'
        : 'Management'

  return (
    <div className="flex min-h-screen bg-slate-950 text-white">
      <Sidebar />

      <div className="flex min-w-0 flex-1 flex-col">
        {/* Header */}
        <header className="flex h-20 shrink-0 items-center justify-between border-b border-slate-800 bg-slate-950 pl-16 pr-4 sm:px-6 md:px-8">
          <div className="min-w-0">
            <p className="truncate text-xs text-slate-500 sm:text-sm">
              {section} / {currentPage}
            </p>

            <h2 className="mt-1 truncate text-lg font-semibold text-white sm:text-xl">
              {currentPage}
            </h2>
          </div>

          {/* Header Actions */}
          <div className="flex items-center gap-2 sm:gap-5">
            <button
              className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-900 px-2.5 py-2 text-slate-400 transition hover:border-slate-700 hover:text-white sm:px-3"
              aria-label="Search"
            >
              <Search className="h-4 w-4" />

              <span className="hidden text-sm md:block">
                Search...
              </span>
            </button>

            <button
              className="relative rounded-lg p-2 text-slate-400 transition hover:bg-slate-800 hover:text-white"
              aria-label="Notifications"
            >
              <Bell className="h-5 w-5" />

              <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-green-400" />
            </button>

            {/* User Profile */}
            <div className="flex items-center gap-3">
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-green-500/10 text-sm font-semibold text-green-400">
                DS
              </div>

              <div className="hidden sm:block">
                <p className="text-sm font-medium text-white">
                  Energy Admin
                </p>

                <p className="text-xs text-slate-500">
                  Administrator
                </p>
              </div>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="min-w-0 flex-1 overflow-y-auto p-4 sm:p-6 md:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

export default DashboardLayout