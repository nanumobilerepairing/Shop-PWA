import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { RepairFilters } from "../../components/repairs/RepairFilters/RepairFilters";

vi.mock("../../services/catalogueService", () => ({
  catalogueService: {
    listBrands: vi.fn().mockResolvedValue([
      { id: 1, brand_name: "Vivo" },
      { id: 2, brand_name: "Samsung" },
    ]),
  },
}));

describe("RepairFilters custom dropdowns & 2-step status", () => {
  it("uses custom SearchableSelect dropdowns and only exposes two repair statuses", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    const handleChange = vi.fn();

    render(
      <QueryClientProvider client={qc}>
        <RepairFilters
          filters={{
            search: "",
            status: "",
            payment_status: "",
            brand_id: "",
            received_from: "",
            received_to: "",
            sort_by: "newest",
          }}
          onChange={handleChange}
          onReset={() => {}}
        />
      </QueryClientProvider>
    );

    // Zero native <select> elements
    expect(document.querySelectorAll("select").length).toBe(0);

    // Date range inputs clearly labeled From / To
    expect(screen.getByText("From")).toBeInTheDocument();
    expect(screen.getByText("To")).toBeInTheDocument();
    expect(screen.getByLabelText("Received from date")).toBeInTheDocument();
    expect(screen.getByLabelText("Received to date")).toBeInTheDocument();

    const statusCombo = screen.getByRole("combobox", { name: /filter by repair status/i });
    fireEvent.click(statusCombo);

    expect(screen.getByRole("option", { name: "In Progress" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Completed" })).toBeInTheDocument();
    expect(screen.queryByRole("option", { name: "Pending Diagnosis" })).not.toBeInTheDocument();
    expect(screen.queryByRole("option", { name: "Delivered" })).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("option", { name: "Completed" }));
    expect(handleChange).toHaveBeenCalledWith({ status: "completed", page: 1 });
  });
});
