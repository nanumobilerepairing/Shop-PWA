import { apiClient } from "./apiClient";

export const reportService = {
  async getCollections(params = {}) {
    const { data } = await apiClient.get("/reports/collections", { params });
    return data;
  },

  async getRepairs(params = {}) {
    const { data } = await apiClient.get("/reports/repairs", { params });
    return data;
  },

  async getBrands() {
    const { data } = await apiClient.get("/reports/brands");
    return data;
  },

  async getServices() {
    const { data } = await apiClient.get("/reports/services");
    return data;
  },

  async exportReport(params = {}) {
    const response = await apiClient.get("/reports/export", {
      params,
      responseType: "blob",
    });
    return response;
  },

  async listRecycleBin() {
    const { data } = await apiClient.get("/recycle-bin");
    return data;
  },

  async restoreFromRecycleBin(entity_type, entity_id) {
    const { data } = await apiClient.post("/recycle-bin/restore", { entity_type, entity_id });
    return data;
  },

  async permanentDelete(entity_type, entity_id) {
    await apiClient.delete(`/recycle-bin/${entity_type}/${entity_id}`);
  },

  async listAuditLogs(params = {}) {
    const { data } = await apiClient.get("/audit-logs", { params });
    return data;
  },
};
