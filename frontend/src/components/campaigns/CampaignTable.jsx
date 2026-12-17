import {
  formatCurrency, formatNumber, formatPercent, formatRatio,
} from "../../utils/format";

const HEADERS = [
  "Campaign", "Platform", "Status", "Spend", "Revenue", "ROAS", "CTR", "Clicks", "Conversions",
];

export default function CampaignTable({ campaigns }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
      <table className="w-full text-left text-sm">
        <thead className="border-b border-slate-200 bg-slate-50 text-slate-600">
          <tr>
            {HEADERS.map((header, index) => (
              <th key={header} className={`px-4 py-3 font-medium ${index > 2 ? "text-right" : ""}`}>
                {header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {campaigns.map((c) => (
            <tr key={c.id} className="border-b border-slate-100 last:border-0">
              <td className="px-4 py-3 font-medium text-slate-900">{c.campaign_name}</td>
              <td className="px-4 py-3 text-slate-600">{c.platform}</td>
              <td className="px-4 py-3">
                <span className="rounded-full bg-slate-100 px-2 py-1 text-xs capitalize text-slate-700">
                  {c.status}
                </span>
              </td>
              <td className="px-4 py-3 text-right">{formatCurrency(c.spend)}</td>
              <td className="px-4 py-3 text-right">{formatCurrency(c.revenue)}</td>
              <td className="px-4 py-3 text-right">{formatRatio(c.roas)}</td>
              <td className="px-4 py-3 text-right">{formatPercent(c.ctr)}</td>
              <td className="px-4 py-3 text-right">{formatNumber(c.clicks)}</td>
              <td className="px-4 py-3 text-right">{formatNumber(c.conversions)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
