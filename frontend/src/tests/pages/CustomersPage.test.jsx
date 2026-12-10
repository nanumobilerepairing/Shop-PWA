import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext";
import { CustomersPage } from "../../pages/CustomersPage/CustomersPage";
import { customerService } from "../../services/customerService";

vi.mock("../../services/customerService", () => ({
  customerService: {
    list: vi.fn().mockResolvedValue({
      items: [
        {
          id: "cust-1",
          full_name: "Ankit Tiwari",
          phone: "9988776655",
          address: "Lal Bangla, Kanpur",
          repair_count: 2,
          outstanding_balance: "0.00",
        },
      ],
      page: 1,
      page_size: 20,
      total: 1,
    }),
    exportPdf: vi.fn().mockResolvedValue({
      data: new Blob(["%PDF-1.4"], { type: "application/pdf" }),
    }),
  },
}));

vi.mock("../../utils/downloadFile", () => ({
  downloadFile: vi.fn(),
}));

describe("CustomersPage PDF export", () => {
  it("exports customer directory PDF filtered by month and year", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <AuthContext.Provider value={{ role: "owner" }}>
          <MemoryRouter>
            <CustomersPage />
          </MemoryRouter>
        </AuthContext.Provider>
      </QueryClientProvider>
    );

    const monthCombo = screen.getByRole("combobox", { name: /filter pdf by month/i });
    fireEvent.click(monthCombo);
    fireEvent.click(await screen.findByRole("option", { name: "December" }));

    const printBtn = screen.getByRole("button", { name: /Print Customer PDF/i });
    fireEvent.click(printBtn);

    const currentYear = new Date().getFullYear();
    await waitFor(() => {
      expect(customerService.exportPdf).toHaveBeenCalledWith({
        month: 12,
        year: currentYear,
        search: undefined,
      });
    });
  });
});
