import { useQuery } from "@tanstack/react-query";
import { catalogueService } from "../services/catalogueService";

export function useModels({ brandId, search = "", page = 1, pageSize = 50, enabled = true } = {}) {
  return useQuery({
    queryKey: ["models", { brandId, search, page, pageSize }],
    queryFn: () =>
      brandId
        ? catalogueService.getBrandModels(brandId, {
            search: search || undefined,
            page,
            page_size: pageSize,
          })
        : catalogueService.searchModels({
            search: search || undefined,
            page,
            page_size: pageSize,
          }),
    enabled: Boolean(enabled && brandId),
    staleTime: 2 * 60_000,
  });
}
