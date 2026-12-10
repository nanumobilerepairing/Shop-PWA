import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MemoryRouter } from "react-router-dom";
import { AuthContext } from "../../context/AuthContext";
import { AllRecordsPage } from "../../pages/AllRecordsPage/AllRecordsPage";
import { repairService } from "../../services/repairService";
import { downloadFile } from "../../utils/downloadFile";

vi.mock("../../services/repairService", () => ({
  repairService: {
    list: vi.fn().mockResolvedValue({
      items: [
        {
          id: "rep-101",
          repair_reference: "NMR-20261210-0001",
          customer_name: "Ankit Tiwari",
          customer_phone: "9988776655",
          brand_name: "Vivo",
          model_name: "V29 Pro",
          masked_imei_1: "8691********012",
          status: "completed",
          payment_status: "paid",
          agreed_amount: "2500.00",
          balance_due: "0.00",
          received_at: "2026-12-10T08:00:00Z",
        },
      ],
      page: 1,
      page_size: 20,
      total: 1,
    }),
    listBrands: vi.fn().mockResolvedValue([]),
    exportBillPdf: vi.fn().mockResolvedValue({
      data: new Blob(["%PDF-1.4"], { type: "application/pdf" }),
    }),
  },
}));

vi.mock("../../utils/downloadFile", () => ({
  downloadFile: vi.fn(),
}));

describe("AllRecordsPage Customer Bill PDF", () => {
  it("downloads the customer bill PDF when clicking Print Bill", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <AuthContext.Provider value={{ role: "owner" }}>
          <MemoryRouter>
            <AllRecordsPage />
          </MemoryRouter>
        </AuthContext.Provider>
      </QueryClientProvider>
    );

    const printButtons = await screen.findAllByRole("button", { name: /Print Bill/i });
    expect(printButtons.length).toBeGreaterThan(0);
    fireEvent.click(printButtons[0]);

    await waitFor(() => {
      expect(repairService.exportBillPdf).toHaveBeenCalledWith("rep-101");
      expect(downloadFile).toHaveBeenCalledWith(expect.any(Blob), "Nanu_Bill_NMR-20261210-0001.pdf");
    });
  });
});
