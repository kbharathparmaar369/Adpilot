from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Campaign, DailyMetric
from app.schemas.upload import RowErrorOut, UploadSummary
from app.services.csv_parser import parse_csv

MAX_ERRORS_SHOWN = 50


def import_campaign_csv(
    db: Session, workspace_id: int, filename: str, content: bytes
) -> UploadSummary:
    """Validate a CSV and save its valid rows into the given workspace."""
    parsed = parse_csv(content)  # raises CsvFormatError if the file is unusable

    campaigns = _load_campaigns(db, workspace_id)
    existing_dates = _load_existing_dates(db, workspace_id)

    imported = 0
    skipped_existing = 0
    created = 0

    for row in parsed.valid_rows:
        key = (row.campaign_name, row.platform)
        campaign = campaigns.get(key)

        if campaign is None:
            campaign = Campaign(
                workspace_id=workspace_id,
                campaign_name=row.campaign_name,
                platform=row.platform,
                campaign_type=row.campaign_type,
                status=row.status,
                start_date=row.start_date or row.report_date,
                end_date=row.end_date,
            )
            campaigns[key] = campaign
            created += 1
        elif (campaign.id, row.report_date) in existing_dates:
            skipped_existing += 1
            continue

        db.add(
            DailyMetric(
                campaign=campaign,
                report_date=row.report_date,
                spend=row.spend,
                impressions=row.impressions,
                clicks=row.clicks,
                conversions=row.conversions,
                revenue=row.revenue,
            )
        )
        imported += 1

    try:
        db.commit()
    except Exception:
        db.rollback()  # all-or-nothing: a failed save leaves no half-imported file
        raise

    return UploadSummary(
        filename=filename,
        rows_in_file=parsed.rows_in_file,
        rows_imported=imported,
        rows_skipped_invalid=len(parsed.errors),
        rows_skipped_existing=skipped_existing,
        campaigns_created=created,
        errors=[
            RowErrorOut(row=e.row_number, message=e.message)
            for e in parsed.errors[:MAX_ERRORS_SHOWN]
        ],
        errors_truncated=len(parsed.errors) > MAX_ERRORS_SHOWN,
    )


def _load_campaigns(db: Session, workspace_id: int) -> dict[tuple[str, str], Campaign]:
    rows = db.scalars(select(Campaign).where(Campaign.workspace_id == workspace_id))
    return {(c.campaign_name, c.platform): c for c in rows}


def _load_existing_dates(db: Session, workspace_id: int) -> set[tuple[int, object]]:
    rows = db.execute(
        select(DailyMetric.campaign_id, DailyMetric.report_date)
        .join(Campaign, Campaign.id == DailyMetric.campaign_id)
        .where(Campaign.workspace_id == workspace_id)
    )
    return {(campaign_id, report_date) for campaign_id, report_date in rows}
