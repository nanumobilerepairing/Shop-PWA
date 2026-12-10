import { useQuery } from "@tanstack/react-query";
import { dashboardService } from "../services/dashboardService";

export function useDashboardSummary() {
  return useQuery({
    queryKey: ["dashboardSummary"],
    queryFn: () => dashboardService.getSummary(),
  });
}

export function useDashboardActivity(limit = 8) {
  return useQuery({
    queryKey: ["dashboardActivity", limit],
    queryFn: () => dashboardService.getActivity(limit),
  });
}

export function useDashboardCharts(days = 14) {
  return useQuery({
    queryKey: ["dashboardCharts", days],
    queryFn: () => dashboardService.getCharts(days),
  });
}
