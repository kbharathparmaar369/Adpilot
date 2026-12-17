import api from "./api";

export async function getCampaigns(params) {
  const response = await api.get("/campaigns", { params });
  return response.data;
}

export async function getFilterOptions() {
  const response = await api.get("/campaigns/filters");
  return response.data;
}

export async function uploadCsv(file) {
  const formData = new FormData();
  formData.append("file", file);
  const response = await api.post("/uploads/csv", formData, { timeout: 60000 });
  return response.data;
}

export async function deleteAllCampaigns() {
  await api.delete("/campaigns");
}
