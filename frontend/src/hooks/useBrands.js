import { useQuery } from "@tanstack/react-query";
import { catalogueService } from "../services/catalogueService";

export function useBrands(search = "", activeOnly = true) {
  return useQuery({
    queryKey: ["brands", { search, activeOnly }],
    queryFn: () => catalogueService.listBrands({ search: search || undefined, active_only: activeOnly }),
    staleTime: 5 * 60_000,
  });
}
