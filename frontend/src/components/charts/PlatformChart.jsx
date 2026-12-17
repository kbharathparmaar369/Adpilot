import {
    Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import {
    formatCompact, formatCurrency, formatPercent, formatRatio,
} from "../../utils/format";

export default function PlatformChart({ platforms }) {
    return (
        <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h3 className="mb-4 font-medium text-slate-900">Platform performance</h3>
            <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={platforms}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="platform" tick={{ fontSize: 12 }} />
                        <YAxis tickFormatter={formatCompact} tick={{ fontSize: 12 }} width={55} />
                        <Tooltip formatter={(value, name) => [formatCurrency(value), name]} />
                        <Legend />
                        <Bar dataKey="spend" name="Spend" fill="#2563eb" />
                        <Bar dataKey="revenue" name="Revenue" fill="#16a34a" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            <table className="mt-4 w-full text-left text-sm">
                <thead className="text-slate-500">
                    <tr>
                        <th className="py-2 font-medium">Platform</th>
                        <th className="py-2 text-right font-medium">ROAS</th>
                        <th className="py-2 text-right font-medium">CTR</th>
                        <th className="py-2 text-right font-medium">CPA</th>
                    </tr>
                </thead>
                <tbody>
                    {platforms.map((row) => (
                        <tr key={row.platform} className="border-t border-slate-100">
                            <td className="py-2 text-slate-900">{row.platform}</td>
                            <td className="py-2 text-right">{formatRatio(row.roas)}</td>
                            <td className="py-2 text-right">{formatPercent(row.ctr)}</td>
                            <td className="py-2 text-right">{formatCurrency(row.cpa, 2)}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}