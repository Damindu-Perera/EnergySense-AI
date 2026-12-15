
import { useQuery } from "@tanstack/react-query";
import { BrainCircuit, Clock3, TrendingUp } from "lucide-react";
import { getNextHourForecast } from "../../services/api/energy";

function EnergyForecastCard() {
  const {
    data: forecast,
    isLoading,
    isError,
  } = useQuery({
    queryKey: ["energy-forecast"],
    queryFn: getNextHourForecast,
    refetchInterval: 60_000,
    retry: 1,
  });

  const targetTime = forecast
    ? new Date(forecast.target_time).toLocaleString()
    : "—";

  return (
    <article className="rounded-2xl border border-cyan-400/20 bg-[#151E2E] p-5">
      <div className="flex items-start justify-between">
        <div>
          <div className="flex items-center gap-2">
            <BrainCircuit size={20} className="text-cyan-400" />
            <p className="text-sm font-medium text-slate-300">
              AI Energy Forecast
            </p>
          </div>

          <p className="mt-4 text-xs text-slate-400">
            Predicted next-hour consumption
          </p>

          <p className="mt-2 text-3xl font-semibold text-white">
            {isLoading
              ? "Loading..."
              : forecast
                ? `${forecast.predicted_energy_kwh.toFixed(2)} ${forecast.unit}`
                : "—"}
          </p>
        </div>

        <div className="rounded-xl bg-cyan-400/10 p-3">
          <TrendingUp size={22} className="text-cyan-400" />
        </div>
      </div>

      <div className="mt-5 space-y-3 border-t border-slate-700/70 pt-4">
        {isError ? (
          <p className="text-sm text-red-400">
            Forecast unavailable. Check your backend and model.
          </p>
        ) : (
          <>
            <div className="flex items-center justify-between text-sm">
              <span className="flex items-center gap-2 text-slate-400">
                <Clock3 size={15} />
                Target time
              </span>
              <span className="text-slate-200">{targetTime}</span>
            </div>

            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-400">AI model</span>
              <span className="text-slate-200">
                {forecast?.model ?? "Loading..."}
              </span>
            </div>
          </>
        )}
      </div>
    </article>
  );
}

export default EnergyForecastCard;
