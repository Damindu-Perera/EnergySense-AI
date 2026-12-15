
import { useMemo, useState } from "react";
import {
  Calculator,
  Euro,
  Info,
  Receipt,
  TrendingUp,
  Zap,
} from "lucide-react";

type ContractType = "fixed" | "spot";

interface ElectricityBillEstimatorProps {
  consumptionKwh: number;
  periodLabel: string;
}

function ElectricityBillEstimator({
  consumptionKwh,
  periodLabel,
}: ElectricityBillEstimatorProps) {
  const [contractType, setContractType] =
    useState<ContractType>("fixed");

  const [energyPrice, setEnergyPrice] = useState(0.10);
  const [spotPrice, setSpotPrice] = useState(0.10);
  const [spotMargin, setSpotMargin] = useState(0.005);
  const [distributionPrice, setDistributionPrice] =
    useState(0.045);
  const [electricityTax, setElectricityTax] =
    useState(0.0279);
  const [monthlyFixedCharge, setMonthlyFixedCharge] =
    useState(4.99);
  const [vatPercentage, setVatPercentage] = useState(25.5);

  const calculation = useMemo(() => {
    const validConsumption = Math.max(0, consumptionKwh);

    const selectedEnergyPrice =
      contractType === "fixed"
        ? energyPrice
        : spotPrice + spotMargin;

    const energyCost =
      validConsumption * selectedEnergyPrice;

    const distributionCost =
      validConsumption * distributionPrice;

    const taxCost =
      validConsumption * electricityTax;

    const subtotal =
      energyCost +
      distributionCost +
      taxCost +
      monthlyFixedCharge;

    const vatAmount = subtotal * (vatPercentage / 100);

    const total = subtotal + vatAmount;

    return {
      energyCost,
      distributionCost,
      taxCost,
      monthlyFixedCharge,
      subtotal,
      vatAmount,
      total,
      selectedEnergyPrice,
    };
  }, [
    consumptionKwh,
    contractType,
    energyPrice,
    spotPrice,
    spotMargin,
    distributionPrice,
    electricityTax,
    monthlyFixedCharge,
    vatPercentage,
  ]);

  const updateNumber = (
    setter: (value: number) => void,
    value: string
  ) => {
    const parsed = Number(value);

    if (Number.isFinite(parsed) && parsed >= 0) {
      setter(parsed);
    }
  };

  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("fi-FI", {
      style: "currency",
      currency: "EUR",
    }).format(value);

  return (
    <section className="space-y-5 rounded-2xl border border-white/[0.07] bg-[#101417] p-4 sm:p-6">
      {/* Header */}
      <div className="flex items-start gap-3">
        <div className="rounded-xl bg-green-400/10 p-3 text-green-400">
          <Calculator className="h-5 w-5" />
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Electricity Bill Estimator
          </h2>

          <p className="mt-1 text-xs text-slate-400">
            Estimate electricity costs using your AI energy forecast.
          </p>
        </div>
      </div>

      {/* Consumption information */}
      <div className="grid grid-cols-2 gap-3">
        <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] p-4">
          <div className="flex items-center gap-2 text-slate-400">
            <Zap className="h-4 w-4 text-green-400" />
            <span className="text-xs">Predicted consumption</span>
          </div>

          <p className="mt-3 text-xl font-bold text-white">
            {consumptionKwh.toFixed(2)} kWh
          </p>

          <p className="mt-1 text-xs text-slate-500">
            {periodLabel}
          </p>
        </div>

        <div className="rounded-xl border border-green-400/20 bg-green-400/[0.06] p-4">
          <div className="flex items-center gap-2 text-green-400">
            <Euro className="h-4 w-4" />
            <span className="text-xs">Estimated total</span>
          </div>

          <p className="mt-3 text-xl font-bold text-white">
            {formatCurrency(calculation.total)}
          </p>

          <p className="mt-1 text-xs text-slate-500">
            Including estimated VAT
          </p>
        </div>
      </div>

      {/* Contract selection */}
      <div>
        <label className="mb-3 block text-sm font-medium text-white">
          Electricity contract
        </label>

        <div className="grid grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => setContractType("fixed")}
            className={`rounded-xl border p-4 text-left transition ${
              contractType === "fixed"
                ? "border-green-400/40 bg-green-400/[0.08]"
                : "border-white/[0.07] bg-white/[0.02] hover:border-white/20"
            }`}
          >
            <p className="text-sm font-semibold text-white">
              Fixed price
            </p>

            <p className="mt-1 text-xs text-slate-500">
              Constant energy price
            </p>
          </button>

          <button
            type="button"
            onClick={() => setContractType("spot")}
            className={`rounded-xl border p-4 text-left transition ${
              contractType === "spot"
                ? "border-green-400/40 bg-green-400/[0.08]"
                : "border-white/[0.07] bg-white/[0.02] hover:border-white/20"
            }`}
          >
            <p className="text-sm font-semibold text-white">
              Nord Pool spot
            </p>

            <p className="mt-1 text-xs text-slate-500">
              Manually entered average price
            </p>
          </button>
        </div>
      </div>

      {/* Price settings */}
      <div className="space-y-4">
        <h3 className="text-sm font-semibold text-white">
          Electricity price settings
        </h3>

        {contractType === "fixed" ? (
          <PriceInput
            label="Fixed energy price"
            value={energyPrice}
            suffix="€/kWh"
            onChange={(value) =>
              updateNumber(setEnergyPrice, value)
            }
          />
        ) : (
          <>
            <PriceInput
              label="Estimated average spot price"
              value={spotPrice}
              suffix="€/kWh"
              onChange={(value) =>
                updateNumber(setSpotPrice, value)
              }
            />

            <PriceInput
              label="Electricity provider margin"
              value={spotMargin}
              suffix="€/kWh"
              onChange={(value) =>
                updateNumber(setSpotMargin, value)
              }
            />
          </>
        )}

        <PriceInput
          label="Electricity distribution price"
          value={distributionPrice}
          suffix="€/kWh"
          onChange={(value) =>
            updateNumber(setDistributionPrice, value)
          }
        />

        <PriceInput
          label="Electricity tax"
          value={electricityTax}
          suffix="€/kWh"
          onChange={(value) =>
            updateNumber(setElectricityTax, value)
          }
        />

        <PriceInput
          label="Monthly fixed charge"
          value={monthlyFixedCharge}
          suffix="€"
          onChange={(value) =>
            updateNumber(setMonthlyFixedCharge, value)
          }
        />

        <PriceInput
          label="VAT"
          value={vatPercentage}
          suffix="%"
          onChange={(value) =>
            updateNumber(setVatPercentage, value)
          }
        />
      </div>

      {/* Cost breakdown */}
      <div className="rounded-xl border border-white/[0.07] bg-[#0b0f11] p-4 sm:p-5">
        <div className="mb-4 flex items-center gap-2">
          <Receipt className="h-4 w-4 text-green-400" />
          <h3 className="text-sm font-semibold text-white">
            Estimated cost breakdown
          </h3>
        </div>

        <div className="space-y-3 text-sm">
          <CostRow
            label="Energy cost"
            value={calculation.energyCost}
          />

          <CostRow
            label="Distribution"
            value={calculation.distributionCost}
          />

          <CostRow
            label="Electricity tax"
            value={calculation.taxCost}
          />

          <CostRow
            label="Monthly fixed charge"
            value={calculation.monthlyFixedCharge}
          />

          <div className="border-t border-white/[0.07] pt-3">
            <CostRow
              label="Subtotal"
              value={calculation.subtotal}
            />

            <div className="mt-3">
              <CostRow
                label={`VAT (${vatPercentage}%)`}
                value={calculation.vatAmount}
              />
            </div>
          </div>

          <div className="mt-3 flex items-center justify-between border-t border-green-400/20 pt-4">
            <span className="font-semibold text-white">
              Estimated total
            </span>

            <span className="text-xl font-bold text-green-400">
              {formatCurrency(calculation.total)}
            </span>
          </div>
        </div>
      </div>

      {/* Information */}
      <div className="flex gap-3 rounded-xl border border-blue-400/10 bg-blue-400/[0.04] p-4">
        <Info className="mt-0.5 h-4 w-4 shrink-0 text-blue-400" />

        <div className="text-xs leading-5 text-slate-400">
          <p>
            This is an approximate estimate, not an actual electricity
            bill. The spot contract calculation uses your manually
            entered average price, not live Nord Pool hourly prices.
          </p>

          <p className="mt-2">
            The calculator applies your entered VAT rate to all
            listed charges. Check your electricity and distribution
            contracts for their actual prices and tax treatment.
          </p>

          <p className="mt-2">
            The monthly fixed charge is included once per estimate.
            For 24-hour or 7-day estimates, this is a full monthly
            charge rather than a prorated amount.
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2 text-xs text-slate-500">
        <TrendingUp className="h-3.5 w-3.5" />
        Energy price used:{" "}
        {formatCurrency(calculation.selectedEnergyPrice)} per kWh
      </div>
    </section>
  );
}

function PriceInput({
  label,
  value,
  suffix,
  onChange,
}: {
  label: string;
  value: number;
  suffix: string;
  onChange: (value: string) => void;
}) {
  return (
    <div>
      <label className="mb-2 block text-xs text-slate-400">
        {label}
      </label>

      <div className="flex items-center rounded-xl border border-white/[0.08] bg-white/[0.025] px-3 transition focus-within:border-green-400/40">
        <input
          type="number"
          min="0"
          step="0.001"
          value={value}
          onChange={(event) => onChange(event.target.value)}
          className="w-full bg-transparent py-3 text-sm text-white outline-none"
        />

        <span className="ml-2 whitespace-nowrap text-xs text-slate-500">
          {suffix}
        </span>
      </div>
    </div>
  );
}

function CostRow({
  label,
  value,
}: {
  label: string;
  value: number;
}) {
  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-slate-400">{label}</span>

      <span className="font-medium tabular-nums text-slate-200">
        {new Intl.NumberFormat("fi-FI", {
          style: "currency",
          currency: "EUR",
        }).format(value)}
      </span>
    </div>
  );
}

export default ElectricityBillEstimator;
