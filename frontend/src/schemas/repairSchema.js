import { z } from "zod";

export const repairServiceLineSchema = z.object({
  category_id: z.coerce.number().int().positive("Select a service category"),
  description: z.string().optional().or(z.literal("")),
  quantity: z.coerce.number().int().min(1).max(100).default(1),
  unit_price: z.coerce.number().min(0, "Price cannot be negative").default(0),
});

export const repairEditSchema = z.object({
  agreed_amount: z.union([z.coerce.number().min(0), z.literal("")]).optional(),
});
