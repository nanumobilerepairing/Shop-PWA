import { z } from "zod";
import { normalizePhone } from "../utils/normalizePhone";

export const customerSchema = z.object({
  full_name: z.string().trim().min(1, "Customer name is required").max(150),
  phone: z
    .string()
    .trim()
    .refine((val) => {
      const digits = normalizePhone(val);
      return digits.length >= 7 && digits.length <= 15;
    }, "Enter a valid mobile number (7–15 digits)"),
  alternate_phone: z
    .string()
    .trim()
    .optional()
    .or(z.literal(""))
    .refine((val) => {
      if (!val) return true;
      const digits = normalizePhone(val);
      return digits.length >= 7 && digits.length <= 15;
    }, "Alternate number must be 7–15 digits"),
  address: z.string().optional().or(z.literal("")),
  notes: z.string().optional().or(z.literal("")),
});
