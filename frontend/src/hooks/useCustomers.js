import { useQuery } from "@tanstack/react-query";
import { customerService } from "../services/customerService";

export function useCustomers(params = {}, options = {}) {
  return useQuery({
    queryKey: ["customers", params],
    queryFn: () => customerService.list(params),
    ...options,
  });
}

export function useCustomerDetail(customerId) {
  return useQuery({
    queryKey: ["customer", customerId],
    queryFn: () => customerService.get(customerId),
    enabled: Boolean(customerId),
  });
}
