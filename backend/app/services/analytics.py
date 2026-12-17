from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics import metrics
from app.analytics.periods import previous_period
from app.models import Campaign, DailyMetric
from app.schemas.analytics import (
    CampaignRow, DashboardResponse, DateRange, Kpis, PlatformRow, TrendPoint,
)

COMPARED_KPIS = (
    "spend", "impressions", "clicks", "conversions", "revenue",
    "ctr", "cpc", "cpm", "cpa", "roas",
)
RANKING_SIZE = 5


def get_dashboard(
    db: Session,
    workspace_id: int,
    start_date: date | None,
    end_date: date | None,
    platform: str | None,
    campaign_id: int | None,
) -> DashboardResponse:
    first_day, last_day = _get_data_bounds(db, workspace_id)
    available_range = DateRange(start=first_day, end=last_day)

    if first_day is None:  # the workspace has no data at all
        empty = Kpis(spend=0, impressions=0, clicks=0, conversions=0, revenue=0)
        return DashboardResponse(
            has_data=False, available_range=available_range,
            applied_range=DateRange(), kpis=empty,
        )

    start = start_date or first_day
    end = end_date or last_day
    current_filters = _filters(workspace_id, start, end, platform, campaign_id)
    kpis = _get_kpis(db, current_filters)

    previous_start, previous_end = previous_period(start, end)
    previous_kpis = _get_kpis(
        db, _filters(workspace_id, previous_start, previous_end, platform, campaign_id)
    )
    has_previous = previous_kpis.impressions > 0 or previous_kpis.spend > 0

    best, worst = _rank_campaigns(db, current_filters)

    return DashboardResponse(
        has_data=True,
        available_range=available_range,
        applied_range=DateRange(start=start, end=end),
        previous_range=DateRange(start=previous_start, end=previous_end) if has_previous else None,
        kpis=kpis,
        previous_kpis=previous_kpis if has_previous else None,
        changes={
            name: metrics.percent_change(getattr(kpis, name), getattr(previous_kpis, name))
            for name in COMPARED_KPIS
        } if has_previous else {},
        trend=_get_trend(db, current_filters),
        platforms=_get_platforms(db, current_filters),
        best_campaigns=best,
        worst_campaigns=worst,
    )


# ---- query helpers -------------------------------------------------------

def _filters(workspace_id, start_date, end_date, platform, campaign_id) -> list:
    # The workspace condition is always first: it keeps every query inside one tenant.
    conditions = [Campaign.workspace_id == workspace_id]
    if start_date:
        conditions.append(DailyMetric.report_date >= start_date)
    if end_date:
        conditions.append(DailyMetric.report_date <= end_date)
    if platform:
        conditions.append(Campaign.platform == platform)
    if campaign_id:
        conditions.append(Campaign.id == campaign_id)
    return conditions


def _base_select(*columns):
    return (
        select(*columns)
        .select_from(DailyMetric)
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
    )


def _sum_columns() -> list:
    return [
        func.coalesce(func.sum(DailyMetric.spend), 0).label("spend"),
        func.coalesce(func.sum(DailyMetric.impressions), 0).label("impressions"),
        func.coalesce(func.sum(DailyMetric.clicks), 0).label("clicks"),
        func.coalesce(func.sum(DailyMetric.conversions), 0).label("conversions"),
        func.coalesce(func.sum(DailyMetric.revenue), 0).label("revenue"),
    ]


def _kpis_from_row(row) -> Kpis:
    spend, revenue = float(row.spend), float(row.revenue)
    impressions, clicks, conversions = int(row.impressions), int(row.clicks), int(row.conversions)
    return Kpis(
        spend=spend, impressions=impressions, clicks=clicks,
        conversions=conversions, revenue=revenue,
        **metrics.calculate_all(spend, impressions, clicks, conversions, revenue),
    )


def _get_data_bounds(db: Session, workspace_id: int) -> tuple[date | None, date | None]:
    row = db.execute(
        _base_select(func.min(DailyMetric.report_date), func.max(DailyMetric.report_date))
        .where(Campaign.workspace_id == workspace_id)
    ).one()
    return row[0], row[1]


def _get_kpis(db: Session, conditions: list) -> Kpis:
    row = db.execute(_base_select(*_sum_columns()).where(*conditions)).one()
    return _kpis_from_row(row)


def _get_trend(db: Session, conditions: list) -> list[TrendPoint]:
    rows = db.execute(
        _base_select(DailyMetric.report_date, *_sum_columns())
        .where(*conditions)
        .group_by(DailyMetric.report_date)
        .order_by(DailyMetric.report_date)
    ).all()
    return [
        TrendPoint(
            report_date=row.report_date, spend=float(row.spend), revenue=float(row.revenue),
            conversions=int(row.conversions), clicks=int(row.clicks),
        )
        for row in rows
    ]


def _get_platforms(db: Session, conditions: list) -> list[PlatformRow]:
    rows = db.execute(
        _base_select(Campaign.platform, *_sum_columns())
        .where(*conditions)
        .group_by(Campaign.platform)
        .order_by(func.sum(DailyMetric.spend).desc())
    ).all()
    return [
        PlatformRow(platform=row.platform, **_kpis_from_row(row).model_dump()) for row in rows
    ]


def _rank_campaigns(db: Session, conditions: list) -> tuple[list[CampaignRow], list[CampaignRow]]:
    """Rank campaigns by ROAS. Campaigns with zero spend have no ROAS and are left out."""
    rows = db.execute(
        _base_select(Campaign.id, Campaign.campaign_name, Campaign.platform, *_sum_columns())
        .where(*conditions)
        .group_by(Campaign.id, Campaign.campaign_name, Campaign.platform)
    ).all()

    ranked = []
    for row in rows:
        spend, revenue = float(row.spend), float(row.revenue)
        roas = metrics.roas(revenue, spend)
        if roas is None:
            continue
        ranked.append(
            CampaignRow(
                id=row.id, campaign_name=row.campaign_name, platform=row.platform,
                spend=spend, revenue=revenue, conversions=int(row.conversions), roas=roas,
            )
        )

    ranked.sort(key=lambda campaign: campaign.roas, reverse=True)
    best = ranked[:RANKING_SIZE]
    best_ids = {campaign.id for campaign in best}
    worst = [c for c in reversed(ranked) if c.id not in best_ids][:RANKING_SIZE]
    return best, worst