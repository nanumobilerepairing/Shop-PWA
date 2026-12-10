import { useQuery } from "@tanstack/react-query";
import { repairService } from "../services/repairService";

export function useRepairs(params = {}, options = {}) {
  return useQuery({
    queryKey: ["repairs", params],
    queryFn: () => repairService.list(params),
    ...options,
  });
}

export function useRepairDetail(repairId) {
  return useQuery({
    queryKey: ["repair", repairId],
    queryFn: () => repairService.get(repairId),
    enabled: Boolean(repairId),
  });
}

export function useServiceCategories(activeOnly = true) {
  return useQuery({
    queryKey: ["serviceCategories", { activeOnly }],
    queryFn: () => repairService.listServiceCategories(activeOnly),
    staleTime: 5 * 60_000,
  });
}
