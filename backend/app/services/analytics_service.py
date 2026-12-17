from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics import metrics
from app.models import Campaign, DailyMetric
from app.schemas.analytics import (
    CampaignRow,
    DashboardResponse,
    DateRange,
    Kpis,
    PlatformRow,
    TrendPoint,
)


def _empty_kpis() -> Kpis:
    return Kpis(spend=0.0, impressions=0, clicks=0, conversions=0, revenue=0.0)


def _build_kpis(
    spend: float, impressions: int, clicks: int, conversions: int, revenue: float
) -> Kpis:
    return Kpis(
        spend=spend,
        impressions=impressions,
        clicks=clicks,
        conversions=conversions,
        revenue=revenue,
        ctr=metrics.ctr(clicks, impressions),
        cpc=metrics.cpc(spend, clicks),
        cpm=metrics.cpm(spend, impressions),
        conversion_rate=metrics.conversion_rate(conversions, clicks),
        cpa=metrics.cpa(spend, conversions),
        roas=metrics.roas(revenue, spend),
    )


def _percent_change(current: float | None, previous: float | None) -> float | None:
    if current is None or previous is None or previous == 0:
        return None
    return ((current - previous) / previous) * 100


def _query_kpis(
    db: Session,
    workspace_id: int,
    start_date: date | None,
    end_date: date | None,
    platform: str | None,
    campaign_id: int | None,
) -> Kpis:
    filters = [Campaign.workspace_id == workspace_id]
    if start_date:
        filters.append(DailyMetric.report_date >= start_date)
    if end_date:
        filters.append(DailyMetric.report_date <= end_date)
    if platform:
        filters.append(Campaign.platform == platform)
    if campaign_id:
        filters.append(Campaign.id == campaign_id)

    row = db.execute(
        select(
            func.coalesce(func.sum(DailyMetric.spend), 0).label("spend"),
            func.coalesce(func.sum(DailyMetric.impressions), 0).label("impressions"),
            func.coalesce(func.sum(DailyMetric.clicks), 0).label("clicks"),
            func.coalesce(func.sum(DailyMetric.conversions), 0).label("conversions"),
            func.coalesce(func.sum(DailyMetric.revenue), 0).label("revenue"),
        )
        .select_from(DailyMetric)
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
        .where(*filters)
    ).one()

    return _build_kpis(
        float(row.spend),
        int(row.impressions),
        int(row.clicks),
        int(row.conversions),
        float(row.revenue),
    )


def get_dashboard(
    db: Session,
    workspace_id: int,
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = None,
    campaign_id: int | None = None,
) -> DashboardResponse:
    min_date, max_date = db.execute(
        select(func.min(DailyMetric.report_date), func.max(DailyMetric.report_date))
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
        .where(Campaign.workspace_id == workspace_id)
    ).one()

    available_range = DateRange(start=min_date, end=max_date)
    if min_date is None or max_date is None:
        return DashboardResponse(
            has_data=False,
            available_range=available_range,
            applied_range=DateRange(),
            kpis=_empty_kpis(),
        )

    applied_start = start_date or min_date
    applied_end = end_date or max_date
    applied_range = DateRange(start=applied_start, end=applied_end)

    kpis = _query_kpis(db, workspace_id, applied_start, applied_end, platform, campaign_id)

    previous_range = None
    previous_kpis = None
    changes: dict[str, float | None] = {}
    if start_date or end_date:
        period_days = (applied_end - applied_start).days + 1
        prev_end = applied_start - timedelta(days=1)
        prev_start = prev_end - timedelta(days=period_days - 1)
        previous_range = DateRange(start=prev_start, end=prev_end)
        previous_kpis = _query_kpis(db, workspace_id, prev_start, prev_end, platform, campaign_id)
        for field in (
            "spend",
            "impressions",
            "clicks",
            "conversions",
            "revenue",
            "ctr",
            "cpc",
            "cpm",
            "conversion_rate",
            "cpa",
            "roas",
        ):
            changes[field] = _percent_change(getattr(kpis, field), getattr(previous_kpis, field))

    filters = [
        Campaign.workspace_id == workspace_id,
        DailyMetric.report_date >= applied_start,
        DailyMetric.report_date <= applied_end,
    ]
    if platform:
        filters.append(Campaign.platform == platform)
    if campaign_id:
        filters.append(Campaign.id == campaign_id)

    trend_rows = db.execute(
        select(
            DailyMetric.report_date,
            func.sum(DailyMetric.spend).label("spend"),
            func.sum(DailyMetric.revenue).label("revenue"),
            func.sum(DailyMetric.conversions).label("conversions"),
            func.sum(DailyMetric.clicks).label("clicks"),
        )
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
        .where(*filters)
        .group_by(DailyMetric.report_date)
        .order_by(DailyMetric.report_date)
    ).all()

    trend = [
        TrendPoint(
            report_date=r.report_date,
            spend=float(r.spend),
            revenue=float(r.revenue),
            conversions=int(r.conversions),
            clicks=int(r.clicks),
        )
        for r in trend_rows
    ]

    platform_rows = db.execute(
        select(
            Campaign.platform,
            func.sum(DailyMetric.spend).label("spend"),
            func.sum(DailyMetric.impressions).label("impressions"),
            func.sum(DailyMetric.clicks).label("clicks"),
            func.sum(DailyMetric.conversions).label("conversions"),
            func.sum(DailyMetric.revenue).label("revenue"),
        )
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
        .where(*filters)
        .group_by(Campaign.platform)
        .order_by(func.sum(DailyMetric.spend).desc())
    ).all()

    platforms = [
        PlatformRow(
            platform=r.platform,
            **_build_kpis(
                float(r.spend),
                int(r.impressions),
                int(r.clicks),
                int(r.conversions),
                float(r.revenue),
            ).model_dump(),
        )
        for r in platform_rows
    ]

    campaign_rows = db.execute(
        select(
            Campaign.id,
            Campaign.campaign_name,
            Campaign.platform,
            func.sum(DailyMetric.spend).label("spend"),
            func.sum(DailyMetric.revenue).label("revenue"),
            func.sum(DailyMetric.conversions).label("conversions"),
        )
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
        .where(*filters)
        .group_by(Campaign.id, Campaign.campaign_name, Campaign.platform)
    ).all()

    campaigns = [
        CampaignRow(
            id=r.id,
            campaign_name=r.campaign_name,
            platform=r.platform,
            spend=float(r.spend),
            revenue=float(r.revenue),
            conversions=int(r.conversions),
            roas=metrics.roas(float(r.revenue), float(r.spend)),
        )
        for r in campaign_rows
    ]
    with_roas = [c for c in campaigns if c.roas is not None]
    best_campaigns = sorted(with_roas, key=lambda c: c.roas, reverse=True)[:5]
    worst_campaigns = sorted(with_roas, key=lambda c: c.roas)[:5]

    return DashboardResponse(
        has_data=True,
        available_range=available_range,
        applied_range=applied_range,
        previous_range=previous_range,
        kpis=kpis,
        previous_kpis=previous_kpis,
        changes=changes,
        trend=trend,
        platforms=platforms,
        best_campaigns=best_campaigns,
        worst_campaigns=worst_campaigns,
    )
