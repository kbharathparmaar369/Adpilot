"""Advertising metric formulas. Every function returns None when the
denominator is zero, so callers never divide by zero or show fake zeros."""


def safe_divide(numerator: float, denominator: float) -> float | None:
    if not denominator:
        return None
    return numerator / denominator


def ctr(clicks: float, impressions: float) -> float | None:
    """Click-through rate, as a percentage."""
    value = safe_divide(clicks, impressions)
    return None if value is None else value * 100


def cpc(spend: float, clicks: float) -> float | None:
    return safe_divide(spend, clicks)


def cpm(spend: float, impressions: float) -> float | None:
    value = safe_divide(spend, impressions)
    return None if value is None else value * 1000


def conversion_rate(conversions: float, clicks: float) -> float | None:
    value = safe_divide(conversions, clicks)
    return None if value is None else value * 100


def cpa(spend: float, conversions: float) -> float | None:
    return safe_divide(spend, conversions)


def roas(revenue: float, spend: float) -> float | None:
    """Return on ad spend: revenue earned per rupee spent (2.0 means 2.0x)."""
    return safe_divide(revenue, spend)

def calculate_all(
    spend: float, impressions: float, clicks: float, conversions: float, revenue: float
) -> dict[str, float | None]:
    """Every derived metric from the five raw totals."""
    return {
        "ctr": ctr(clicks, impressions),
        "cpc": cpc(spend, clicks),
        "cpm": cpm(spend, impressions),
        "conversion_rate": conversion_rate(conversions, clicks),
        "cpa": cpa(spend, conversions),
        "roas": roas(revenue, spend),
    }


def percent_change(current: float | None, previous: float | None) -> float | None:
    """Percentage change from previous to current. None when it can't be computed."""
    if current is None or previous is None or previous == 0:
        return None
    return (current - previous) / previous * 100
