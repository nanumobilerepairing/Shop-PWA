import { apiClient } from "./apiClient";

export const deviceService = {
  async list(params = {}) {
    const { data } = await apiClient.get("/devices", { params });
    return data;
  },

  async lookupByImei(imei) {
    const { data } = await apiClient.post("/devices/lookup", { imei });
    return data;
  },

  async register(payload) {
    const { data } = await apiClient.post("/devices", payload);
    return data;
  },

  async update(id, payload) {
    const { data } = await apiClient.patch(`/devices/${id}`, payload);
    return data;
  },
};
