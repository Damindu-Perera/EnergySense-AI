import { BrowserRouter, Routes, Route } from 'react-router-dom'

import DashboardLayout from './layouts/DashboardLayout'
import Dashboard from './pages/Dashboard'
import Forecasting from './pages/Forecasting'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<DashboardLayout />}>
          <Route path="/" element={<Dashboard />} />

          {/* Placeholder pages - we'll build these later */}
          <Route
            path="/monitoring"
            element={<PlaceholderPage title="Live Monitoring" />}
          />

          <Route
            path="/analytics"
            element={<PlaceholderPage title="Energy Analytics" />}
          />

          <Route
            path="/devices"
            element={<PlaceholderPage title="Devices" />}
          />

          <Route
            path="/forecasting"
            element={<Forecasting />}
          />

          <Route
            path="/alerts"
            element={<PlaceholderPage title="Alerts" />}
          />

          <Route
            path="/recommendations"
            element={<PlaceholderPage title="Recommendations" />}
          />

          <Route
            path="/settings"
            element={<PlaceholderPage title="Settings" />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

function PlaceholderPage({ title }: { title: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-8">
      <h1 className="text-2xl font-bold text-white">{title}</h1>

      <p className="mt-2 text-slate-400">
        This page will be developed in a future milestone.
      </p>
    </div>
  )
}

export default App