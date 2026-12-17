import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import TrendChart from "../components/charts/TrendChart";
import PlatformChart from "../components/charts/PlatformChart";
import CampaignRanking from "../components/dashboard/CampaignRanking";
import DashboardFilters from "../components/dashboard/DashboardFilters";
import KpiCard from "../components/dashboard/KpiCard";
import { KPI_DEFINITIONS } from "../components/dashboard/kpiConfig";
import { getDashboard } from "../services/analyticsService";
import { getFilterOptions } from "../services/campaignService";
import { getErrorMessage } from "../utils/errors";
import { formatCurrency, formatNumber, toIsoDate } from "../utils/format";

const NO_FILTERS = { startDate: "", endDate: "", platform: "", campaignId: "" };

export default function Dashboard() {
  const [filters, setFilters] = useState(NO_FILTERS);
  const [options, setOptions] = useState({ platforms: [], campaigns: [] });
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getFilterOptions().then(setOptions).catch(() => { });
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError("");
    getDashboard(filters)
      .then((result) => !cancelled && setData(result))
      .catch((err) => !cancelled && setError(getErrorMessage(err)))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [filters]);

  function updateFilters(patch) {
    setFilters((current) => ({ ...current, ...patch }));
  }

  // Presets count back from the newest date in the data, not from today.
  function applyPreset(days) {
    if (days === 0) {
      updateFilters({ startDate: "", endDate: "" });
      return;
    }
    const newest = data?.available_range?.end;
    if (!newest) return;
    const start = new Date(newest + "T00:00:00");
    start.setDate(start.getDate() - (days - 1));
    updateFilters({ startDate: toIsoDate(start), endDate: newest });
  }

  if (error) {
    return <p className="rounded-lg bg-red-50 p-4 text-red-700">{error}</p>;
  }
  if (!data) {
    return <p className="text-slate-500">Loading dashboard...</p>;
  }
  if (!data.has_data) {
    return (
      <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center">
        <p className="text-slate-600">No advertising data yet.</p>
        <Link to="/campaigns" className="mt-2 inline-block font-medium text-blue-600 hover:underline">
          Upload a CSV on the Campaigns page
        </Link>
      </div>
    );
  }

  const noResults = data.trend.length === 0;

  return (
    <div className={`space-y-6 ${loading ? "opacity-60" : ""}`}>
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">Overview</h1>
        {data.applied_range.start && (
          <p className="text-sm text-slate-500">
            {data.applied_range.start} to {data.applied_range.end}
            {data.previous_range &&
              ` · compared with ${data.previous_range.start} to ${data.previous_range.end}`}
          </p>
        )}
      </div>

      <DashboardFilters
        filters={filters}
        options={options}
        availableRange={data.available_range}
        onChange={updateFilters}
        onPreset={applyPreset}
      />

      {noResults ? (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-500">
          No data for the selected filters.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-5">
            {KPI_DEFINITIONS.map((kpi) => (
              <KpiCard
                key={kpi.key}
                label={kpi.label}
                value={kpi.format(data.kpis[kpi.key])}
                change={data.changes[kpi.key]}
                better={kpi.better}
              />
            ))}
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <TrendChart
              title="Spend and revenue"
              data={data.trend}
              formatValue={formatCurrency}
              series={[
                { key: "spend", label: "Spend", color: "#2563eb" },
                { key: "revenue", label: "Revenue", color: "#16a34a" },
              ]}
            />
            <TrendChart
              title="Conversions"
              data={data.trend}
              formatValue={formatNumber}
              series={[{ key: "conversions", label: "Conversions", color: "#0f766e" }]}
            />
          </div>

          <PlatformChart platforms={data.platforms} />

          <div className="grid gap-6 lg:grid-cols-2">
            <CampaignRanking title="Highest ROAS" campaigns={data.best_campaigns} tone="good" />
            <CampaignRanking title="Lowest ROAS" campaigns={data.worst_campaigns} tone="bad" />
          </div>

          <p className="text-xs text-slate-400">
            Ratios use totals (CTR = total clicks ÷ total impressions). ROAS is revenue per ₹1 of
            ad spend. It is not profit or ROI. Percentage changes compare with the previous
            period of equal length.
          </p>
        </>
      )}
    </div>
  );
}