import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";
import { BrandModelSelector } from "../../components/repairs/BrandModelSelector/BrandModelSelector";
import { catalogueService } from "../../services/catalogueService";

vi.mock("../../services/catalogueService", () => ({
  catalogueService: {
    listBrands: vi.fn().mockResolvedValue([
      { id: 1, brand_name: "Vivo" },
      { id: 2, brand_name: "Samsung" },
    ]),
    createBrand: vi.fn().mockResolvedValue({
      id: 3,
      brand_name: "Nothing",
      is_active: true,
    }),
    getBrandModels: vi.fn().mockImplementation((brandId) => {
      if (Number(brandId) === 1) {
        return Promise.resolve({
          items: [
            { id: 101, brand_id: 1, brand_name: "Vivo", model_name: "Vivo V40", is_custom: false, aliases: [] },
          ],
          page: 1,
          page_size: 60,
          total: 1,
        });
      }
      return Promise.resolve({
        items: [
          { id: 201, brand_id: 2, brand_name: "Samsung", model_name: "Galaxy S24", is_custom: false, aliases: [] },
        ],
        page: 1,
        page_size: 60,
        total: 1,
      });
    }),
    createModel: vi.fn().mockResolvedValue({
      id: 199,
      brand_id: 1,
      brand_name: "Vivo",
      model_name: "Vivo Y100 Custom",
      is_custom: true,
      aliases: [],
    }),
  },
}));

function Wrapper({ onOuterSubmit = () => {} }) {
  const [brandId, setBrandId] = useState("");
  const [modelId, setModelId] = useState("");
  return (
    <form onSubmit={onOuterSubmit}>
      <BrandModelSelector
        brandId={brandId}
        modelId={modelId}
        onBrandChange={setBrandId}
        onModelChange={setModelId}
      />
      <div data-testid="selected-brand">{brandId || "none"}</div>
      <div data-testid="selected-model">{modelId || "none"}</div>
    </form>
  );
}

describe("BrandModelSelector dependent dropdowns (TC-02, TC-03, TC-04)", () => {
  it("loads brand-specific models and resets selected model when brand changes", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <Wrapper />
      </QueryClientProvider>
    );

    const combos = screen.getAllByRole("combobox");
    fireEvent.click(combos[0]);

    const vivoOption = await screen.findByText("Vivo");
    fireEvent.click(vivoOption);

    await waitFor(() => expect(catalogueService.getBrandModels).toHaveBeenCalledWith(1, expect.anything()));

    fireEvent.click(combos[1]);
    const v40Option = await screen.findByText("Vivo V40");
    fireEvent.click(v40Option);
    expect(screen.getByTestId("selected-model").textContent).toBe("101");

    // Change brand to Samsung -> model selection must reset
    fireEvent.click(combos[0]);
    const samsungOption = await screen.findByText("Samsung");
    fireEvent.click(samsungOption);

    expect(screen.getByTestId("selected-model").textContent).toBe("none");
  });

  it("saves missing custom model without triggering outer form submit or reset", async () => {
    const outerSubmit = vi.fn((e) => e.preventDefault());
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <Wrapper onOuterSubmit={outerSubmit} />
      </QueryClientProvider>
    );

    const combos = screen.getAllByRole("combobox");
    fireEvent.click(combos[0]);
    fireEvent.click(await screen.findByText("Vivo"));

    fireEvent.click(combos[1]);
    const addBtn = await screen.findByText("Add Missing Model");
    fireEvent.click(addBtn);

    const modelInput = await screen.findByPlaceholderText(/Z11x 5G/i);
    fireEvent.change(modelInput, { target: { value: "Vivo Y100 Custom" } });

    const saveBtn = screen.getByRole("button", { name: /Save & Select Model/i });
    fireEvent.click(saveBtn);

    await waitFor(() => expect(catalogueService.createModel).toHaveBeenCalledTimes(1));
    await waitFor(() => expect(screen.getByTestId("selected-model").textContent).toBe("199"));
    expect(outerSubmit).not.toHaveBeenCalled();
  });

  it("saves missing brand from dropdown without triggering outer form submit or reset", async () => {
    const outerSubmit = vi.fn((e) => e.preventDefault());
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <Wrapper onOuterSubmit={outerSubmit} />
      </QueryClientProvider>
    );

    const combos = screen.getAllByRole("combobox");
    fireEvent.click(combos[0]);

    const addBrandBtn = await screen.findByText("Add Missing Brand");
    fireEvent.click(addBrandBtn);

    const brandInput = await screen.findByPlaceholderText(/Nothing \/ CMF/i);
    fireEvent.change(brandInput, { target: { value: "Nothing" } });

    const saveBrandBtn = screen.getByRole("button", { name: /Save & Select Brand/i });
    fireEvent.click(saveBrandBtn);

    await waitFor(() => expect(catalogueService.createBrand).toHaveBeenCalledTimes(1));
    await waitFor(() => expect(screen.getByTestId("selected-brand").textContent).toBe("3"));
    expect(outerSubmit).not.toHaveBeenCalled();
  });
});
