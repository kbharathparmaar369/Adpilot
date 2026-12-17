from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_workspace
from app.models import Workspace
from app.schemas.analytics import DashboardResponse
from app.services import analytics_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardResponse)
def dashboard_summary(
    start_date: date | None = None,
    end_date: date | None = None,
    platform: str | None = None,
    campaign_id: int | None = None,
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db),
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "start_date must not be after end_date.")
    return analytics_service.get_dashboard(
        db, workspace.id, start_date, end_date, platform, campaign_id
    )