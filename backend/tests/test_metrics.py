from datetime import date

import pytest

from app.analytics import metrics
from app.analytics.periods import previous_period


def test_formulas_with_known_numbers():
    assert metrics.ctr(clicks=200, impressions=10_000) == pytest.approx(2.0)
    assert metrics.cpc(spend=1000, clicks=200) == pytest.approx(5.0)
    assert metrics.cpm(spend=1000, impressions=10_000) == pytest.approx(100.0)
    assert metrics.conversion_rate(conversions=20, clicks=200) == pytest.approx(10.0)
    assert metrics.cpa(spend=1000, conversions=20) == pytest.approx(50.0)
    assert metrics.roas(revenue=3000, spend=1000) == pytest.approx(3.0)


def test_zero_denominators_return_none_not_zero_or_error():
    assert metrics.ctr(10, 0) is None
    assert metrics.cpc(100, 0) is None
    assert metrics.cpa(100, 0) is None
    assert metrics.roas(500, 0) is None


def test_overall_ctr_is_weighted_not_an_average_of_campaign_ctrs():
    # Campaign A: 1% CTR on 1,000 impressions. Campaign B: 10% CTR on 100 impressions.
    # A simple average of the two CTRs would be 5.5%. The correct weighted CTR is:
    total_clicks = 10 + 10
    total_impressions = 1_000 + 100
    assert metrics.ctr(total_clicks, total_impressions) == pytest.approx(1.818, abs=0.001)


def test_calculate_all_returns_every_metric():
    result = metrics.calculate_all(
        spend=1000, impressions=10_000, clicks=200, conversions=20, revenue=3000
    )
    assert set(result) == {"ctr", "cpc", "cpm", "conversion_rate", "cpa", "roas"}
    assert result["roas"] == pytest.approx(3.0)


def test_percent_change():
    assert metrics.percent_change(150, 100) == pytest.approx(50.0)
    assert metrics.percent_change(50, 100) == pytest.approx(-50.0)
    assert metrics.percent_change(10, 0) is None
    assert metrics.percent_change(None, 100) is None


def test_previous_period_has_equal_length_and_ends_the_day_before():
    assert previous_period(date(2025, 1, 11), date(2025, 1, 20)) == (
        date(2025, 1, 1), date(2025, 1, 10),
    )