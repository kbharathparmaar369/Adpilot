from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.analytics import metrics
from app.models import Campaign, DailyMetric
from app.schemas.campaign import (
    CampaignListItem, CampaignListResponse, CampaignOption, FilterOptions,
)


def list_campaigns(
    db: Session,
    workspace_id: int,
    search: str | None,
    platform: str | None,
    campaign_status: str | None,
    page: int,
    page_size: int,
) -> CampaignListResponse:
    # Every query starts from the workspace filter: this is the tenant isolation.
    filters = [Campaign.workspace_id == workspace_id]
    if search and search.strip():
        filters.append(Campaign.campaign_name.ilike(f"%{search.strip()}%"))
    if platform:
        filters.append(Campaign.platform == platform)
    if campaign_status:
        filters.append(Campaign.status == campaign_status)

    # Totals per campaign, summed in the database.
    totals = (
        select(
            DailyMetric.campaign_id.label("campaign_id"),
            func.sum(DailyMetric.spend).label("spend"),
            func.sum(DailyMetric.impressions).label("impressions"),
            func.sum(DailyMetric.clicks).label("clicks"),
            func.sum(DailyMetric.conversions).label("conversions"),
            func.sum(DailyMetric.revenue).label("revenue"),
        )
        .group_by(DailyMetric.campaign_id)
        .subquery()
    )
    spend = func.coalesce(totals.c.spend, 0)

    rows = db.execute(
        select(
            Campaign,
            spend.label("spend"),
            func.coalesce(totals.c.impressions, 0).label("impressions"),
            func.coalesce(totals.c.clicks, 0).label("clicks"),
            func.coalesce(totals.c.conversions, 0).label("conversions"),
            func.coalesce(totals.c.revenue, 0).label("revenue"),
        )
        .outerjoin(totals, totals.c.campaign_id == Campaign.id)
        .where(*filters)
        .order_by(spend.desc(), Campaign.campaign_name)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    total = db.scalar(select(func.count()).select_from(Campaign).where(*filters))

    items = []
    for row in rows:
        campaign = row.Campaign
        row_spend, row_revenue = float(row.spend), float(row.revenue)
        impressions, clicks = int(row.impressions), int(row.clicks)
        items.append(
            CampaignListItem(
                id=campaign.id,
                campaign_name=campaign.campaign_name,
                platform=campaign.platform,
                status=campaign.status,
                start_date=campaign.start_date,
                spend=row_spend,
                impressions=impressions,
                clicks=clicks,
                conversions=int(row.conversions),
                revenue=row_revenue,
                ctr=metrics.ctr(clicks, impressions),
                cpc=metrics.cpc(row_spend, clicks),
                roas=metrics.roas(row_revenue, row_spend),
            )
        )

    return CampaignListResponse(items=items, total=total, page=page, page_size=page_size)


def get_filter_options(db: Session, workspace_id: int) -> FilterOptions:
    platforms = db.scalars(
        select(Campaign.platform)
        .where(Campaign.workspace_id == workspace_id)
        .distinct()
        .order_by(Campaign.platform)
    ).all()
    statuses = db.scalars(
        select(Campaign.status)
        .where(Campaign.workspace_id == workspace_id)
        .distinct()
        .order_by(Campaign.status)
    ).all()
    return FilterOptions(platforms=list(platforms), statuses=list(statuses))
    campaign_rows = db.execute(
        select(Campaign.id, Campaign.campaign_name)
        .where(Campaign.workspace_id == workspace_id)
        .order_by(Campaign.campaign_name)
    ).all()
    return FilterOptions(
        platforms=list(platforms),
        statuses=list(statuses),
        campaigns=[CampaignOption(id=row.id, name=row.campaign_name) for row in campaign_rows],
    )
    


def delete_all_campaigns(db: Session, workspace_id: int) -> None:
    """Remove every campaign in this workspace. Their metrics go too (ON DELETE CASCADE)."""
    db.execute(delete(Campaign).where(Campaign.workspace_id == workspace_id))
    db.commit()
