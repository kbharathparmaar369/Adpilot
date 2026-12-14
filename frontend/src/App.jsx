import { useEffect, useState } from "react";
import { getHealth } from "./services/healthService";

function StatusRow({ label, value }) {
  const isOk = value === "ok";
  return (
    <div className="flex items-center justify-between border-b border-slate-200 py-3">
      <span className="text-slate-600">{label}</span>
      <span
        className={`rounded-full px-3 py-1 text-sm font-medium ${isOk ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"
          }`}
      >
        {value}
      </span>
    </div>
  );
}

export default function App() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch(() => setError("Cannot reach the backend. Is it running on port 8000?"));
  }, []);

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-semibold text-slate-900">AdPilot</h1>
        <p className="mb-6 text-sm text-slate-500">
          Turn advertising data into smarter decisions.
        </p>

        {error && <p className="text-red-600">{error}</p>}
        {!health && !error && <p className="text-slate-500">Checking system status...</p>}

        {health && (
          <>
            <StatusRow label="Backend" value={health.status === "ok" ? "ok" : "degraded"} />
            <StatusRow label="Database" value={health.database} />
            <p className="mt-4 text-xs text-slate-400">
              Environment: {health.environment}
            </p>
          </>
        )}
      </div>
    </div>
  );
}