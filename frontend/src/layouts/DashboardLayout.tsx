
import { Outlet, useLocation } from "react-router-dom";
import { Bell, Search, Sun } from "lucide-react";

import Sidebar from "../components/dashboard/Sidebar";

const pageTitles: Record<string, string> = {
  "/": "Dashboard Overview",
  "/monitoring": "Live Monitoring",
  "/analytics": "Energy Analytics",
  "/devices": "Device Management",
  "/forecasting": "AI Energy Forecasts",
  "/alerts": "System Alerts",
  "/recommendations": "Energy Recommendations",
  "/settings": "Settings",
};

function DashboardLayout() {
  const location = useLocation();

  const currentPage =
    pageTitles[location.pathname] ?? "Dashboard";

  const section =
    location.pathname === "/" ||
    location.pathname === "/monitoring" ||
    location.pathname === "/analytics"
      ? "Overview"
      : location.pathname === "/settings"
        ? "System"
        : "Management";

  return (
    <div className="flex min-h-screen bg-[#080a0c] text-white">
      <Sidebar />

      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Navigation */}
        <header className="sticky top-0 z-30 flex h-[76px] shrink-0 items-center justify-between border-b border-white/[0.06] bg-[#080a0c]/95 pl-16 pr-4 backdrop-blur-xl sm:px-6 md:px-8">
          <div className="min-w-0">
            <p className="text-[10px] font-medium uppercase tracking-[0.18em] text-slate-500">
              {section} / {currentPage}
            </p>

            <h2 className="mt-1 truncate text-base font-semibold text-white sm:text-lg">
              {currentPage}
            </h2>
          </div>

          <div className="flex items-center gap-2 sm:gap-4">
            {/* Search */}
            <div className="hidden items-center gap-2 rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2 text-slate-500 transition focus-within:border-green-400/30 sm:flex">
              <Search className="h-4 w-4" />

              <input
                type="text"
                placeholder="Search..."
                className="w-28 bg-transparent text-sm text-white outline-none placeholder:text-slate-600 md:w-40"
                aria-label="Search"
              />

              <span className="hidden rounded border border-white/10 px-1.5 py-0.5 text-[10px] text-slate-600 lg:block">
                /
              </span>
            </div>

            {/* Theme indicator */}
            <button
              className="hidden h-10 w-10 items-center justify-center rounded-xl border border-white/[0.06] text-slate-400 transition hover:bg-white/5 hover:text-white sm:flex"
              aria-label="Appearance"
            >
              <Sun className="h-4 w-4" />
            </button>

            {/* Notifications */}
            <button
              className="relative flex h-10 w-10 items-center justify-center rounded-xl border border-white/[0.06] text-slate-400 transition hover:bg-white/5 hover:text-white"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />

              <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-green-400" />
            </button>

            {/* Profile */}
            <div className="flex items-center gap-2 border-l border-white/[0.07] pl-3 sm:gap-3 sm:pl-4">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl border border-green-400/10 bg-green-400/10 text-xs font-bold text-green-400">
                EA
              </div>

              <div className="hidden sm:block">
                <p className="text-xs font-medium text-white">
                  Energy Admin
                </p>

                <p className="mt-0.5 text-[10px] text-slate-500">
                  Administrator
                </p>
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="min-w-0 flex-1 p-4 sm:p-6 md:p-8">
          <div className="mx-auto w-full max-w-[1600px]">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}

export default DashboardLayout;
