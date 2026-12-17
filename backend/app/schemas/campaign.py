from datetime import date

from pydantic import BaseModel


class CampaignListItem(BaseModel):
    id: int
    campaign_name: str
    platform: str
    status: str
    start_date: date | None
    spend: float
    impressions: int
    clicks: int
    conversions: int
    revenue: float
    ctr: float | None
    cpc: float | None
    roas: float | None


class CampaignListResponse(BaseModel):
    items: list[CampaignListItem]
    total: int
    page: int
    page_size: int


class CampaignOption(BaseModel):
    id: int
    name: str


class FilterOptions(BaseModel):
    platforms: list[str]
    statuses: list[str]
    campaigns: list[CampaignOption]
