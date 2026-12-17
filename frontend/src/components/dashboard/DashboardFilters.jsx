const PRESETS = [
    { label: "All data", days: 0 },
    { label: "Last 30 days", days: 30 },
    { label: "Last 14 days", days: 14 },
];

export default function DashboardFilters({
    filters, options, availableRange, onChange, onPreset,
}) {
    const inputClass = "rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm";

    return (
        <div className="space-y-3">
            <div className="flex flex-wrap items-center gap-3">
                <input
                    type="date"
                    value={filters.startDate}
                    min={availableRange?.start || undefined}
                    max={availableRange?.end || undefined}
                    onChange={(e) => onChange({ startDate: e.target.value })}
                    className={inputClass}
                />
                <span className="text-sm text-slate-400">to</span>
                <input
                    type="date"
                    value={filters.endDate}
                    min={availableRange?.start || undefined}
                    max={availableRange?.end || undefined}
                    onChange={(e) => onChange({ endDate: e.target.value })}
                    className={inputClass}
                />
                <select
                    value={filters.platform}
                    onChange={(e) => onChange({ platform: e.target.value })}
                    className={inputClass}
                >
                    <option value="">All platforms</option>
                    {options.platforms.map((name) => (
                        <option key={name} value={name}>{name}</option>
                    ))}
                </select>
                <select
                    value={filters.campaignId}
                    onChange={(e) => onChange({ campaignId: e.target.value })}
                    className={`${inputClass} max-w-xs`}
                >
                    <option value="">All campaigns</option>
                    {options.campaigns.map((campaign) => (
                        <option key={campaign.id} value={campaign.id}>{campaign.name}</option>
                    ))}
                </select>
            </div>
            <div className="flex gap-2">
                {PRESETS.map((preset) => (
                    <button
                        key={preset.label}
                        onClick={() => onPreset(preset.days)}
                        className="rounded-full border border-slate-300 bg-white px-3 py-1 text-xs text-slate-700 hover:bg-slate-50"
                    >
                        {preset.label}
                    </button>
                ))}
            </div>
        </div>
    );
}