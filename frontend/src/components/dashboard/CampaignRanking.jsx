import { formatCurrency, formatRatio } from "../../utils/format";

export default function CampaignRanking({ title, campaigns, tone }) {
    const roasColor = tone === "good" ? "text-green-600" : "text-red-600";

    return (
        <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h3 className="mb-3 font-medium text-slate-900">{title}</h3>
            {campaigns.length === 0 ? (
                <p className="text-sm text-slate-500">Not enough campaigns to rank.</p>
            ) : (
                <ul className="divide-y divide-slate-100">
                    {campaigns.map((campaign) => (
                        <li key={campaign.id} className="flex items-center justify-between py-2 text-sm">
                            <div className="min-w-0 pr-3">
                                <p className="truncate font-medium text-slate-900">{campaign.campaign_name}</p>
                                <p className="text-xs text-slate-500">
                                    {campaign.platform} · spent {formatCurrency(campaign.spend)}
                                </p>
                            </div>
                            <span className={`shrink-0 font-semibold ${roasColor}`}>
                                {formatRatio(campaign.roas)}
                            </span>
                        </li>
                    ))}
                </ul>
            )}
        </div>
    );
}