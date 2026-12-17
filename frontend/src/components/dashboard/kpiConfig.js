import {
    formatCurrency, formatNumber, formatPercent, formatRatio,
} from "../../utils/format";

// better: which direction of change is good. Spend and volume are neutral.
export const KPI_DEFINITIONS = [
    { key: "spend", label: "Total Spend", format: formatCurrency, better: "neutral" },
    { key: "revenue", label: "Total Revenue", format: formatCurrency, better: "up" },
    { key: "roas", label: "ROAS", format: formatRatio, better: "up" },
    { key: "conversions", label: "Conversions", format: formatNumber, better: "up" },
    { key: "impressions", label: "Impressions", format: formatNumber, better: "neutral" },
    { key: "clicks", label: "Clicks", format: formatNumber, better: "up" },
    { key: "ctr", label: "CTR", format: formatPercent, better: "up" },
    { key: "cpc", label: "CPC", format: (v) => formatCurrency(v, 2), better: "down" },
    { key: "cpm", label: "CPM", format: (v) => formatCurrency(v, 2), better: "down" },
    { key: "cpa", label: "CPA", format: (v) => formatCurrency(v, 2), better: "down" },
];