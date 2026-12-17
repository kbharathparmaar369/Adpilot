export default function KpiCard({ label, value, change, better }) {
    const hasChange = change !== null && change !== undefined;

    // Green when the change is good, red when it is bad, grey when neutral.
    let tone = "text-slate-500";
    if (hasChange && better !== "neutral" && change !== 0) {
        tone = (change > 0) === (better === "up") ? "text-green-600" : "text-red-600";
    }
    const arrow = !hasChange || change === 0 ? "" : change > 0 ? "▲ " : "▼ ";

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
            <p className="mt-1 text-2xl font-semibold text-slate-900">{value}</p>
            <p className={`mt-1 text-xs ${tone}`}>
                {hasChange
                    ? `${arrow}${Math.abs(change).toFixed(1)}% vs previous period`
                    : "No comparison available"}
            </p>
        </div>
    );
}