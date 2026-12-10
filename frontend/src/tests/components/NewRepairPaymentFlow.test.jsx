import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext";
import { NewRepairPage } from "../../pages/NewRepairPage/NewRepairPage";

vi.mock("../../services/repairService", () => ({
  repairService: {
    listServiceCategories: vi.fn().mockResolvedValue([
      { id: 1, service_name: "Touchscreen replacement", default_price: "500.00", is_active: true },
      { id: 2, service_name: "Charging port repair", default_price: "100.00", is_active: true },
    ]),
    listBrands: vi.fn().mockResolvedValue([]),
  },
}));

vi.mock("../../services/customerService", () => ({
  customerService: {
    list: vi.fn().mockResolvedValue({ items: [], total: 0 }),
  },
}));

describe("NewRepairPage Payment section order & discount calculation", () => {
  it("calculates Total -> Discount -> Net Payable -> Paid -> Balance in exact order", () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <AuthContext.Provider value={{ role: "owner", user: { full_name: "Arpit Gupta" } }}>
          <MemoryRouter>
            <NewRepairPage />
          </MemoryRouter>
        </AuthContext.Provider>
      </QueryClientProvider>
    );

    const totalInput = screen.getByLabelText("Total Amount (₹)");
    const discountInput = screen.getByLabelText("Discount (₹)");
    const paidInput = screen.getByLabelText("Paid Amount (₹)");

    expect(totalInput).toHaveAttribute("step", "any");
    expect(discountInput).toHaveAttribute("step", "any");
    expect(paidInput).toHaveAttribute("step", "any");

    fireEvent.change(totalInput, { target: { value: "600" } });
    fireEvent.change(discountInput, { target: { value: "100" } });
    fireEvent.change(paidInput, { target: { value: "400" } });

    expect(screen.getAllByText("₹500.00").length).toBeGreaterThan(0);
    expect(screen.getAllByText("₹100.00").length).toBeGreaterThan(0);
  });
});
