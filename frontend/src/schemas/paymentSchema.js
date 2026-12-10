import { z } from "zod";

export const paymentSchema = z.object({
  amount: z.coerce.number().positive("Amount must be greater than ₹0"),
  payment_method: z.enum(["cash", "upi"]).default("cash"),
});

export const refundSchema = z.object({
  amount: z.coerce.number().positive("Refund amount must be greater than ₹0"),
  payment_method: z.enum(["cash", "upi"]).default("cash"),
  notes: z.string().trim().min(3, "A brief reason is required for refunds").max(500),
});
