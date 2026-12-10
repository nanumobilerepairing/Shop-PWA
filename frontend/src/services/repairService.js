import { apiClient } from "./apiClient";

export const repairService = {
  async list(params = {}) {
    const { data } = await apiClient.get("/repairs", { params });
    return data;
  },

  async get(id) {
    const { data } = await apiClient.get(`/repairs/${id}`);
    return data;
  },

  async create(payload) {
    const { data } = await apiClient.post("/repairs", payload);
    return data;
  },

  async update(id, payload) {
    const { data } = await apiClient.patch(`/repairs/${id}`, payload);
    return data;
  },

  async remove(id) {
    await apiClient.delete(`/repairs/${id}`);
  },

  async changeStatus(id, payload) {
    const { data } = await apiClient.patch(`/repairs/${id}/status`, payload);
    return data;
  },

  async getHistory(id) {
    const { data } = await apiClient.get(`/repairs/${id}/history`);
    return data;
  },

  async restore(id) {
    const { data } = await apiClient.post(`/repairs/${id}/restore`);
    return data;
  },

  async getPayments(id) {
    const { data } = await apiClient.get(`/repairs/${id}/payments`);
    return data;
  },

  async exportBillPdf(id) {
    return apiClient.get(`/repairs/${id}/bill/pdf`, { responseType: "blob" });
  },

  async listServiceCategories(activeOnly = true) {
    const { data } = await apiClient.get("/services", { params: { active_only: activeOnly } });
    return data;
  },

  async createServiceCategory(payload) {
    const { data } = await apiClient.post("/services", payload);
    return data;
  },

  async updateServiceCategory(id, payload) {
    const { data } = await apiClient.patch(`/services/${id}`, payload);
    return data;
  },
};
