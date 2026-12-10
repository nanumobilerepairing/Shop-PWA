import { describe, expect, it } from "vitest";
import { calculateBalance, computeRepairDiscount } from "../../utils/calculateBalance";
import { formatCurrency } from "../../utils/formatCurrency";
import { generateUUID } from "../../utils/generateUUID";
import { normalizePhone } from "../../utils/normalizePhone";
import { maskIMEI, validateIMEI } from "../../utils/validateIMEI";

describe("Frontend utility helpers", () => {
  it("calculates net paid, balance due, and payment status accurately", () => {
    const partial = calculateBalance({ agreedAmount: 2500, advanceAmount: 500, totalReceipts: 1000 });
    expect(partial.netPaid).toBe(1500);
    expect(partial.balanceDue).toBe(1000);
    expect(partial.paymentStatus).toBe("partially_paid");

    const overpaid = calculateBalance({ agreedAmount: 1000, totalReceipts: 1200 });
    expect(overpaid.balanceDue).toBe(-200);
    expect(overpaid.paymentStatus).toBe("overpaid");
  });

  it("computes repair subtotal and discount cleanly", () => {
    const info = computeRepairDiscount({
      estimated_amount: "4500.00",
      agreed_amount: "4300.00",
      services: [
        { quantity: 1, unit_price: "4200.00" },
        { quantity: 1, unit_price: "300.00" },
      ],
    });
    expect(info.subtotal).toBe(4500);
    expect(info.discount).toBe(200);
    expect(info.finalTotal).toBe(4300);

    const noDiscount = computeRepairDiscount({
      estimated_amount: "1500.00",
      agreed_amount: "1500.00",
      services: [{ quantity: 1, unit_price: "1500.00" }],
    });
    expect(noDiscount.discount).toBe(0);
    expect(noDiscount.finalTotal).toBe(1500);
  });

  it("formats Indian Rupee amounts", () => {
    expect(formatCurrency(2500)).toBe("₹2,500.00");
  });

  it("normalizes Indian phone numbers", () => {
    expect(normalizePhone("+91 088080 90800")).toBe("8808090800");
    expect(normalizePhone("+91 98765-43210")).toBe("9876543210");
  });

  it("validates and masks IMEI strings", () => {
    expect(validateIMEI("356938035643809")).toBe(true);
    expect(validateIMEI("12345")).toBe(false);
    expect(maskIMEI("356938035643809")).toBe("***********3809");
  });

  it("generates valid UUIDs even when crypto.randomUUID is unavailable", () => {
    const orig = globalThis.crypto.randomUUID;
    Object.defineProperty(globalThis.crypto, "randomUUID", { value: undefined, configurable: true });
    try {
      const id = generateUUID();
      expect(id).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
    } finally {
      Object.defineProperty(globalThis.crypto, "randomUUID", { value: orig, configurable: true });
    }
  });
});
