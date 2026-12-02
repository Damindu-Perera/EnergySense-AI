
import { useState } from "react";
import { NavLink } from "react-router-dom";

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
} from "lucide-react";

const overviewItems = [
  { name: "Dashboard", path: "/", icon: LayoutDashboard },
  { name: "Live Monitoring", path: "/monitoring", icon: Activity },
  { name: "Energy Analytics", path: "/analytics", icon: BarChart3 },
];

const managementItems = [
  { name: "Devices", path: "/devices", icon: Cpu },
  { name: "AI Forecasts", path: "/forecasting", icon: BrainCircuit },
  { name: "Alerts", path: "/alerts", icon: Bell },
  { name: "Recommendations", path: "/recommendations", icon: Lightbulb },
];

interface NavigationProps {
  compact?: boolean;
  onNavigate?: () => void;
}

function Navigation({ compact = false, onNavigate }: NavigationProps) {
  const renderGroup = (
    title: string,
    items: typeof overviewItems
  ) => (
    <div>
      {!compact && (
        <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.2em] text-slate-600">
          {title}
        </p>
      )}

      <div className="space-y-2">
        {items.map((item) => {
          const Icon = item.icon;

          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === "/"}
              onClick={onNavigate}
              title={compact ? item.name : undefined}
              aria-label={item.name}
              className={({ isActive }) =>
                `group relative flex items-center rounded-xl transition-all duration-200 ${
                  compact
                    ? "mx-auto h-11 w-11 justify-center"
                    : "gap-3 px-3 py-3"
                } ${
                  isActive
                    ? "bg-green-400/10 text-green-400"
                    : "text-slate-500 hover:bg-white/5 hover:text-white"
                }`
              }
            >
              <Icon className="h-5 w-5 shrink-0" />

              {!compact && (
                <span className="text-sm font-medium">
                  {item.name}
                </span>
              )}

              {compact && (
                <span className="pointer-events-none absolute left-14 z-50 whitespace-nowrap rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-xs text-white opacity-0 shadow-xl transition group-hover:opacity-100">
                  {item.name}
                </span>
              )}
            </NavLink>
          );
        })}
      </div>
    </div>
  );

  return (
    <nav className="flex-1 space-y-8 overflow-y-auto px-3 py-7">
      {renderGroup("Overview", overviewItems)}
      {renderGroup("Management", managementItems)}
    </nav>
  );
}

function Sidebar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const closeMobileMenu = () => setMobileMenuOpen(false);

  return (
    <>
      {/* Desktop Sidebar */}
      <aside className="hidden h-screen w-[76px] shrink-0 flex-col items-center border-r border-white/[0.06] bg-[#090b0d] md:flex">
        {/* Logo */}
        <NavLink
          to="/"
          title="EnergySense AI"
          className="mt-5 flex h-11 w-11 items-center justify-center rounded-xl border border-green-400/10 bg-green-400/10 text-green-400 transition hover:bg-green-400/20"
        >
          <Zap className="h-6 w-6" />
        </NavLink>

        <Navigation compact />

        {/* Bottom Navigation */}
        <div className="mb-5 flex flex-col items-center gap-3 border-t border-white/[0.06] pt-5">
          <NavLink
            to="/settings"
            title="Settings"
            aria-label="Settings"
            className={({ isActive }) =>
              `flex h-11 w-11 items-center justify-center rounded-xl transition ${
                isActive
                  ? "bg-green-400/10 text-green-400"
                  : "text-slate-500 hover:bg-white/5 hover:text-white"
              }`
            }
          >
            <Settings className="h-5 w-5" />
          </NavLink>

          <div
            title="System operational"
            className="flex h-10 w-10 items-center justify-center"
          >
            <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-green-400 shadow-[0_0_12px_rgba(74,222,128,0.5)]" />
          </div>
        </div>
      </aside>

      {/* Mobile Menu Button */}
      <button
        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        className="fixed left-4 top-4 z-[70] flex h-10 w-10 items-center justify-center rounded-xl border border-white/10 bg-[#111419] text-slate-300 md:hidden"
        aria-label={mobileMenuOpen ? "Close menu" : "Open menu"}
      >
        {mobileMenuOpen ? (
          <X className="h-5 w-5" />
        ) : (
          <Menu className="h-5 w-5" />
        )}
      </button>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <button
          className="fixed inset-0 z-[60] bg-black/70 backdrop-blur-sm md:hidden"
          onClick={closeMobileMenu}
          aria-label="Close navigation overlay"
        />
      )}

      {/* Mobile Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-[65] flex w-72 flex-col border-r border-white/[0.06] bg-[#090b0d] transition-transform duration-300 md:hidden ${
          mobileMenuOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex h-20 items-center gap-3 border-b border-white/[0.06] px-6">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-green-400/10 text-green-400">
            <Zap className="h-6 w-6" />
          </div>

          <div>
            <h1 className="text-base font-bold text-white">
              EnergySense AI
            </h1>
            <p className="text-[9px] tracking-[0.2em] text-slate-500">
              SMART ENERGY PLATFORM
            </p>
          </div>
        </div>

        <Navigation onNavigate={closeMobileMenu} />

        <div className="border-t border-white/[0.06] p-4">
          <NavLink
            to="/settings"
            onClick={closeMobileMenu}
            className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-400 hover:bg-white/5 hover:text-white"
          >
            <Settings className="h-5 w-5" />
            Settings
          </NavLink>

          <div className="mt-3 flex items-center gap-2 px-3 text-xs text-green-400">
            <span className="h-2 w-2 rounded-full bg-green-400" />
            System operational
          </div>
        </div>
      </aside>
    </>
  );
}

export default Sidebar;
