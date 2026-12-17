import {
    CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import { formatCompact, formatShortDate } from "../../utils/format";

// series: [{ key, label, color }]
export default function TrendChart({ title, data, series, formatValue }) {
    return (
        <div className="rounded-xl border border-slate-200 bg-white p-5">
            <h3 className="mb-4 font-medium text-slate-900">{title}</h3>
            <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="report_date" tickFormatter={formatShortDate} tick={{ fontSize: 12 }} minTickGap={30} />
                        <YAxis tickFormatter={formatCompact} tick={{ fontSize: 12 }} width={55} />
                        <Tooltip
                            labelFormatter={formatShortDate}
                            formatter={(value, name) => [formatValue(value), name]}
                        />
                        <Legend />
                        {series.map((item) => (
                            <Line
                                key={item.key}
                                type="monotone"
                                dataKey={item.key}
                                name={item.label}
                                stroke={item.color}
                                strokeWidth={2}
                                dot={data.length < 20}
                            />
                        ))}
                    </LineChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}