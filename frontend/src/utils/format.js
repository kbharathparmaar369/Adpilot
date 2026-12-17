const EMPTY = "—";

export function formatCurrency(value, decimals = 0) {
  if (value === null || value === undefined) return EMPTY;
  return (
    "₹" +
    Number(value).toLocaleString("en-IN", {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })
  );
}

export function formatNumber(value) {
  if (value === null || value === undefined) return EMPTY;
  return Number(value).toLocaleString("en-IN");
}

export function formatPercent(value) {
  if (value === null || value === undefined) return EMPTY;
  return `${value.toFixed(2)}%`;
}

export function formatRatio(value) {
  if (value === null || value === undefined) return EMPTY;
  return `${value.toFixed(2)}x`;
}

// Short number for chart axes: 1.2L, 45K ...
export function formatCompact(value) {
  return new Intl.NumberFormat("en-IN", { notation: "compact" }).format(value);
}

export function formatShortDate(isoDate) {
  return new Date(isoDate + "T00:00:00").toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
  });
}

// Local-time YYYY-MM-DD. toISOString() would shift the date in India (UTC+5:30).
export function toIsoDate(date) {
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${month}-${day}`;
}