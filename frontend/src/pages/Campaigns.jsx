import { useEffect, useState } from "react";
import CampaignTable from "../components/campaigns/CampaignTable";
import UploadPanel from "../components/campaigns/UploadPanel";
import {
  deleteAllCampaigns, getCampaigns, getFilterOptions,
} from "../services/campaignService";
import { getErrorMessage } from "../utils/errors";

const PAGE_SIZE = 20;

export default function Campaigns() {
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [platform, setPlatform] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [refreshKey, setRefreshKey] = useState(0);

  const [data, setData] = useState(null);
  const [filterOptions, setFilterOptions] = useState({ platforms: [], statuses: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Wait 400 ms after typing stops before searching.
  useEffect(() => {
    const timer = setTimeout(() => {
      setSearch(searchInput);
      setPage(1);
    }, 400);
    return () => clearTimeout(timer);
  }, [searchInput]);

  useEffect(() => {
    getFilterOptions().then(setFilterOptions).catch(() => {});
  }, [refreshKey]);

  useEffect(() => {
    let cancelled = false; // ignore answers that arrive after the filters changed again
    setLoading(true);
    setError("");
    getCampaigns({ search, platform, status, page, page_size: PAGE_SIZE })
      .then((result) => !cancelled && setData(result))
      .catch((err) => !cancelled && setError(getErrorMessage(err)))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [search, platform, status, page, refreshKey]);

  function refresh() {
    setPage(1);
    setRefreshKey((key) => key + 1);
  }

  async function handleClearAll() {
    if (!window.confirm("Delete ALL campaigns and metrics in your workspace? This cannot be undone.")) {
      return;
    }
    try {
      await deleteAllCampaigns();
      refresh();
    } catch (err) {
      setError(getErrorMessage(err));
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;
  const hasFilters = search || platform || status;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-slate-900">Campaigns</h1>
        <button onClick={handleClearAll} className="text-sm text-red-600 hover:underline">
          Clear all data
        </button>
      </div>

      <UploadPanel onUploaded={refresh} />

      <div className="flex flex-wrap gap-3">
        <input
          type="text"
          placeholder="Search campaigns..."
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          className="w-64 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        />
        <select
          value={platform}
          onChange={(e) => { setPlatform(e.target.value); setPage(1); }}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All platforms</option>
          {filterOptions.platforms.map((name) => (
            <option key={name} value={name}>{name}</option>
          ))}
        </select>
        <select
          value={status}
          onChange={(e) => { setStatus(e.target.value); setPage(1); }}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="">All statuses</option>
          {filterOptions.statuses.map((name) => (
            <option key={name} value={name} className="capitalize">{name}</option>
          ))}
        </select>
      </div>

      {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      {loading && !data && <p className="text-slate-500">Loading campaigns...</p>}

      {data && data.items.length === 0 && !loading && (
        <div className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-500">
          {hasFilters
            ? "No campaigns match your filters."
            : "No campaigns yet. Upload a CSV file to get started."}
        </div>
      )}

      {data && data.items.length > 0 && (
        <>
          <CampaignTable campaigns={data.items} />
          <div className="flex items-center justify-between text-sm text-slate-600">
            <span>{data.total} campaigns</span>
            <div className="flex items-center gap-3">
              <button
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1 disabled:opacity-40"
              >
                Previous
              </button>
              <span>Page {page} of {totalPages}</span>
              <button
                disabled={page >= totalPages}
                onClick={() => setPage(page + 1)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-1 disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
