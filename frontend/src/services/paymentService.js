import { apiClient } from "./apiClient";

export const paymentService = {
  async list(params = {}) {
    const { data } = await apiClient.get("/payments", { params });
    return data;
  },

  async create(payload) {
    const { data } = await apiClient.post("/payments", payload);
    return data;
  },

  async getSummary() {
    const { data } = await apiClient.get("/payments/summary");
    return data;
  },

  async refund(paymentId, payload) {
    const { data } = await apiClient.post(`/payments/${paymentId}/refund`, payload);
    return data;
  },
};
