from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_workspace
from app.models import Workspace
from app.schemas.campaign import CampaignListResponse, FilterOptions
from app.services import campaign_service

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])


@router.get("", response_model=CampaignListResponse)
def list_campaigns(
    search: str | None = Query(None, max_length=100),
    platform: str | None = None,
    campaign_status: str | None = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db),
):
    return campaign_service.list_campaigns(
        db, workspace.id, search, platform, campaign_status, page, page_size
    )


@router.get("/filters", response_model=FilterOptions)
def get_filter_options(
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db),
):
    return campaign_service.get_filter_options(db, workspace.id)


@router.delete("", status_code=204)
def delete_all_campaigns(
    workspace: Workspace = Depends(get_current_workspace),
    db: Session = Depends(get_db),
):
    campaign_service.delete_all_campaigns(db, workspace.id)
