from datetime import date

from pydantic import BaseModel


class DateRange(BaseModel):
    start: date | None = None
    end: date | None = None


class Kpis(BaseModel):
    spend: float
    impressions: int
    clicks: int
    conversions: int
    revenue: float
    ctr: float | None = None
    cpc: float | None = None
    cpm: float | None = None
    conversion_rate: float | None = None
    cpa: float | None = None
    roas: float | None = None


class TrendPoint(BaseModel):
    report_date: date
    spend: float
    revenue: float
    conversions: int
    clicks: int


class PlatformRow(Kpis):
    platform: str


class CampaignRow(BaseModel):
    id: int
    campaign_name: str
    platform: str
    spend: float
    revenue: float
    conversions: int
    roas: float | None


class DashboardResponse(BaseModel):
    has_data: bool
    available_range: DateRange
    applied_range: DateRange
    previous_range: DateRange | None = None
    kpis: Kpis
    previous_kpis: Kpis | None = None
    changes: dict[str, float | None] = {}
    trend: list[TrendPoint] = []
    platforms: list[PlatformRow] = []
    best_campaigns: list[CampaignRow] = []
    worst_campaigns: list[CampaignRow] = []