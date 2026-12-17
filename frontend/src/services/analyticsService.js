import api from "./api";

export async function getDashboard(filters = {}) {
  const params = {};
  if (filters.startDate) params.start_date = filters.startDate;
  if (filters.endDate) params.end_date = filters.endDate;
  if (filters.platform) params.platform = filters.platform;
  if (filters.campaignId) params.campaign_id = filters.campaignId;

  const response = await api.get("/dashboard/summary", { params });
  return response.data;
}
