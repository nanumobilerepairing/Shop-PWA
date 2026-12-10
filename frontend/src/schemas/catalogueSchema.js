import { z } from "zod";

export const customModelSchema = z.object({
  brand_id: z.coerce.number().int().positive("Brand is required"),
  model_name: z.string().trim().min(1, "Model name is required").max(200),
});
