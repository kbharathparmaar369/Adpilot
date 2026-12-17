"""Generates SYNTHETIC daily campaign data with planted problems, so the
problem-detection engine (Day 4) can be tested against known answers.
This is NOT real advertising-platform data."""
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np

OUTPUT_FILE = (
    Path(__file__).resolve().parents[2] / "data" / "synthetic" / "synthetic_daily_campaigns.csv"
)
DAYS = 90
rng = np.random.default_rng(42)  # fixed seed: same file every run

# name, platform, daily impressions, CTR, conversion rate, cost per click, order value, scenario
CAMPAIGNS = [
    ("[Synthetic] Brand Search - Normal", "Google Ads", 12000, 0.040, 0.050, 8.0, 1800, "normal"),
    ("[Synthetic] Shopping - Strong", "Google Ads", 15000, 0.035, 0.080, 6.0, 2200, "normal"),
    ("[Synthetic] Reels - Declining ROAS", "Instagram", 20000, 0.020, 0.040, 10.0, 1600, "declining"),
    ("[Synthetic] Retargeting - Spend Spike", "Facebook", 9000, 0.030, 0.060, 7.0, 1700, "spend_spike"),
    ("[Synthetic] Stories - CTR Drop", "Instagram", 18000, 0.025, 0.045, 9.0, 1500, "ctr_drop"),
    ("[Synthetic] Display - Conversion Drop", "Google Ads", 25000, 0.015, 0.050, 5.0, 1900, "conversion_drop"),
]


def noise() -> float:
    return float(rng.normal(1.0, 0.05))


def build_rows() -> list[dict]:
    last_day = date.today() - timedelta(days=1)
    rows = []

    for name, platform, base_impressions, base_ctr, base_cvr, base_cpc, order_value, scenario in CAMPAIGNS:
        for day_index in range(DAYS):
            days_from_end = DAYS - 1 - day_index
            report_date = last_day - timedelta(days=days_from_end)

            impressions = int(rng.normal(base_impressions, base_impressions * 0.08))
            ctr = base_ctr * noise()
            conversion_rate = base_cvr * noise()
            cpc = base_cpc * noise()

            # Daily budget is planned against the expected number of clicks.
            spend = int(impressions * ctr) * cpc

            if scenario == "declining":
                conversion_rate *= 1 - 0.5 * day_index / (DAYS - 1)  # slow 50% decay
            elif scenario == "spend_spike" and days_from_end < 14:
                spend *= 2.5  # more spend, same clicks and conversions
            elif scenario == "ctr_drop" and days_from_end < 14:
                ctr *= 0.55  # fewer clicks for the same budget, so CPC rises
            elif scenario == "conversion_drop" and days_from_end < 10:
                conversion_rate *= 0.3

            clicks = int(impressions * ctr)
            conversions = int(rng.binomial(clicks, min(conversion_rate, 1.0)))
            revenue = conversions * order_value * noise()

            rows.append(
                {
                    "campaign_name": name,
                    "platform": platform,
                    "report_date": report_date.isoformat(),
                    "spend": round(spend, 2),
                    "impressions": impressions,
                    "clicks": clicks,
                    "conversions": conversions,
                    "revenue": round(revenue, 2),
                    "status": "active",
                }
            )
    return rows


if __name__ == "__main__":
    rows = build_rows()
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic rows to {OUTPUT_FILE}")
