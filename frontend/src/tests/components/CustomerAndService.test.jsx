import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";
import { CustomerForm } from "../../components/repairs/CustomerForm/CustomerForm";
import { ServiceSelector } from "../../components/repairs/ServiceSelector/ServiceSelector";
import { customerService } from "../../services/customerService";
import { repairService } from "../../services/repairService";

vi.mock("../../services/customerService", () => ({
  customerService: {
    list: vi.fn().mockResolvedValue({
      items: [
        {
          id: 42,
          full_name: "Rajesh Verma",
          phone: "9876543210",
          address: "Lal Bangla, Kanpur",
        },
      ],
      page: 1,
      page_size: 5,
      total: 1,
    }),
  },
}));

vi.mock("../../services/repairService", () => ({
  repairService: {
    listServiceCategories: vi.fn().mockResolvedValue([
      { id: 1, service_name: "Display replacement", default_price: "2500" },
      { id: 2, service_name: "Battery replacement", default_price: "1200" },
    ]),
    createServiceCategory: vi.fn().mockResolvedValue({
      id: 9,
      service_name: "Face ID Flex Repair",
      default_price: "1800",
      is_active: true,
    }),
  },
}));

function CustomerFormHarness() {
  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [fields, setFields] = useState({ full_name: "", phone: "", address: "" });

  return (
    <div>
      <CustomerForm
        selectedCustomer={selectedCustomer}
        onSelectCustomer={(customer) => {
          setSelectedCustomer(customer);
          setFields({
            full_name: customer.full_name,
            phone: customer.phone,
            address: customer.address || "",
          });
        }}
        onClearCustomer={() => setSelectedCustomer(null)}
        customerFields={fields}
        onChangeField={(key, val) => setFields((prev) => ({ ...prev, [key]: val }))}
      />
      <div data-testid="selected-customer">{selectedCustomer?.full_name || "none"}</div>
    </div>
  );
}

function ServiceSelectorHarness() {
  const [services, setServices] = useState([
    { category_id: "", description: "", quantity: 1, unit_price: "0" },
  ]);

  return (
    <div>
      <ServiceSelector services={services} onChange={setServices} />
      <div data-testid="service-price">{services[0]?.unit_price || "0"}</div>
    </div>
  );
}

describe("CustomerForm name search and ServiceSelector custom dropdown", () => {
  it("searches existing customers by name as well as phone and allows reusing a match", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <CustomerFormHarness />
      </QueryClientProvider>
    );

    const lookupInput = screen.getByPlaceholderText(/Type mobile number or customer name/i);
    fireEvent.change(lookupInput, { target: { value: "Rajesh" } });

    await waitFor(() => {
      expect(customerService.list).toHaveBeenCalledWith({
        search: "Rajesh",
        page: 1,
        page_size: 5,
      });
    });

    await waitFor(() => {
      expect(screen.getByText("Rajesh Verma")).toBeInTheDocument();
    });

    fireEvent.click(screen.getByText("Rajesh Verma"));
    expect(screen.getByTestId("selected-customer").textContent).toBe("Rajesh Verma");
  });

  it("renders 'Select service...' placeholder and updates unit price from custom SearchableSelect", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <ServiceSelectorHarness />
      </QueryClientProvider>
    );

    await waitFor(() => {
      expect(repairService.listServiceCategories).toHaveBeenCalledWith(true);
    });

    const serviceCombo = screen.getByRole("combobox");
    expect(serviceCombo).toHaveTextContent("Select service...");

    fireEvent.click(serviceCombo);

    const batteryOption = await screen.findByText("Battery replacement");
    fireEvent.click(batteryOption);

    expect(serviceCombo).toHaveTextContent("Battery replacement");
    expect(screen.getByTestId("service-price").textContent).toBe("1200");
  });

  it("saves missing service from dropdown and updates service price immediately", async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <ServiceSelectorHarness />
      </QueryClientProvider>
    );

    const serviceCombo = screen.getByRole("combobox");
    fireEvent.click(serviceCombo);

    const addSvcBtn = await screen.findByText("Add Missing Service");
    fireEvent.click(addSvcBtn);

    const nameInput = await screen.findByPlaceholderText(/Face ID Flex Repair/i);
    fireEvent.change(nameInput, { target: { value: "Face ID Flex Repair" } });

    const priceInput = screen.getByPlaceholderText(/e\.g\. 1500/i);
    fireEvent.change(priceInput, { target: { value: "1800" } });

    fireEvent.click(screen.getByRole("button", { name: /Save & Select Service/i }));

    await waitFor(() => expect(repairService.createServiceCategory).toHaveBeenCalledTimes(1));
    await waitFor(() => expect(serviceCombo).toHaveTextContent("Face ID Flex Repair"));
    expect(screen.getByTestId("service-price").textContent).toBe("1800");
  });
});
