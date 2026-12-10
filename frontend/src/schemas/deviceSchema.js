import { z } from "zod";
import { validateIMEI } from "../utils/validateIMEI";

export const deviceSchema = z.object({
  model_id: z.coerce.number().int().positive("Select a mobile model"),
  imei_1: z
    .string()
    .trim()
    .optional()
    .or(z.literal(""))
    .refine(validateIMEI, "IMEI 1 must be 14–16 digits"),
  imei_2: z
    .string()
    .trim()
    .optional()
    .or(z.literal(""))
    .refine(validateIMEI, "IMEI 2 must be 14–16 digits"),
  colour: z.string().max(60).optional().or(z.literal("")),
});
