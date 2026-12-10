import { apiClient } from "./apiClient";

export const dashboardService = {
  async getSummary() {
    const { data } = await apiClient.get("/dashboard/summary");
    return data;
  },

  async getActivity(limit = 8) {
    const { data } = await apiClient.get("/dashboard/activity", { params: { limit } });
    return data;
  },

  async getCharts(days = 14) {
    const { data } = await apiClient.get("/dashboard/charts", { params: { days } });
    return data;
  },
};
