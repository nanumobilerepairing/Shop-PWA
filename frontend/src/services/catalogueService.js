import { apiClient } from "./apiClient";

export const catalogueService = {
  async listBrands(params = {}) {
    const { data } = await apiClient.get("/brands", { params });
    return data;
  },

  async createBrand(payload) {
    const { data } = await apiClient.post("/brands", payload);
    return data;
  },

  async updateBrand(id, payload) {
    const { data } = await apiClient.patch(`/brands/${id}`, payload);
    return data;
  },

  async getBrandModels(brandId, params = {}) {
    const { data } = await apiClient.get(`/brands/${brandId}/models`, { params });
    return data;
  },

  async searchModels(params = {}) {
    const { data } = await apiClient.get("/models", { params });
    return data;
  },

  async createModel(payload) {
    const { data } = await apiClient.post("/models", payload);
    return data;
  },

  async updateModel(id, payload) {
    const { data } = await apiClient.patch(`/models/${id}`, payload);
    return data;
  },

  async importCsv(file, sourceName = "csv_upload") {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("source_name", sourceName);
    const { data } = await apiClient.post("/catalogue/import", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  },

  async listImportLogs() {
    const { data } = await apiClient.get("/catalogue/import-logs");
    return data;
  },
};
