import { useQuery } from "@tanstack/react-query";
import { paymentService } from "../services/paymentService";

export function usePayments(params = {}, options = {}) {
  return useQuery({
    queryKey: ["payments", params],
    queryFn: () => paymentService.list(params),
    ...options,
  });
}

export function usePaymentSummary() {
  return useQuery({
    queryKey: ["paymentSummary"],
    queryFn: () => paymentService.getSummary(),
  });
}
