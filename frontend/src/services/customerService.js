import { apiClient } from "./apiClient";

export const customerService = {
  async list(params = {}) {
    const { data } = await apiClient.get("/customers", { params });
    return data;
  },

  async get(id) {
    const { data } = await apiClient.get(`/customers/${id}`);
    return data;
  },

  async create(payload) {
    const { data } = await apiClient.post("/customers", payload);
    return data;
  },

  async update(id, payload) {
    const { data } = await apiClient.patch(`/customers/${id}`, payload);
    return data;
  },

  async remove(id) {
    await apiClient.delete(`/customers/${id}`);
  },

  async getRepairs(id) {
    const { data } = await apiClient.get(`/customers/${id}/repairs`);
    return data;
  },

  async getDevices(id) {
    const { data } = await apiClient.get(`/customers/${id}/devices`);
    return data;
  },

  async exportPdf(params = {}) {
    const response = await apiClient.get("/customers/export/pdf", {
      params,
      responseType: "blob",
    });
    return response;
  },
};
