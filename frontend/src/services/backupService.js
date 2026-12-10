import { apiClient } from "./apiClient";

export const backupService = {
  async list() {
    const { data } = await apiClient.get("/backups");
    return data;
  },

  async trigger(backup_type = "manual") {
    const { data } = await apiClient.post("/backups", { backup_type });
    return data;
  },

  async getDownloadUrl(backupId) {
    const { data } = await apiClient.get(`/backups/${backupId}/download`);
    return data;
  },
};
