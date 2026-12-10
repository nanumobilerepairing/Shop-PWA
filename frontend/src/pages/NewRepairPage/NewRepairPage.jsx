import { useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Plus, Printer, RotateCcw } from "lucide-react";
import toast from "react-hot-toast";
import { useRepairBillDownload } from "../../hooks/useRepairBillDownload";
import { repairService } from "../../services/repairService";
import { customerService } from "../../services/customerService";
import { extractErrorMessage } from "../../services/apiClient";
import { formatCurrency } from "../../utils/formatCurrency";
import { generateUUID } from "../../utils/generateUUID";
import { calculateBalance, computeRepairDiscount } from "../../utils/calculateBalance";
import { normalizePhone } from "../../utils/normalizePhone";
import { validateIMEI } from "../../utils/validateIMEI";
import { CustomerForm } from "../../components/repairs/CustomerForm/CustomerForm";
import { DeviceForm } from "../../components/repairs/DeviceForm/DeviceForm";
import { ServiceSelector } from "../../components/repairs/ServiceSelector/ServiceSelector";
import { PaymentForm } from "../../components/repairs/PaymentForm/PaymentForm";
import { RepairSummary } from "../../components/repairs/RepairSummary/RepairSummary";
import { Input } from "../../components/common/Input/Input";
import { Button } from "../../components/common/Button/Button";
import { MascotIllustration } from "../../components/mascot/MascotIllustration/MascotIllustration";
import "./NewRepairPage.css";

const DRAFT_STORAGE_KEY = "nanu_new_repair_draft_v2";

const EMPTY_CUSTOMER = {
  full_name: "",
  phone: "",
  alternate_phone: "",
  address: "",
};

const EMPTY_DEVICE = {
  brand_id: "",
  model_id: "",
  imei_1: "",
  imei_2: "",
  colour: "",
};

const EMPTY_PAYMENT = {
  amount: "",
  payment_method: "cash",
};

export function NewRepairPage() {
  const [searchParams] = useSearchParams();
  const queryClient = useQueryClient();
  const { downloadingBillId, downloadBill } = useRepairBillDownload();

  const [selectedCustomer, setSelectedCustomer] = useState(null);
  const [customerFields, setCustomerFields] = useState(EMPTY_CUSTOMER);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [deviceFields, setDeviceFields] = useState(EMPTY_DEVICE);
  const [services, setServices] = useState([{ category_id: "", description: "", quantity: 1, unit_price: "0" }]);
  const [discountInput, setDiscountInput] = useState("");
  const [manualGrossTotal, setManualGrossTotal] = useState(null);
  const [totalAmountInput, setTotalAmountInput] = useState("");
  const [totalManuallyEdited, setTotalManuallyEdited] = useState(false);
  const [paymentFields, setPaymentFields] = useState(EMPTY_PAYMENT);
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [createdRepair, setCreatedRepair] = useState(null);
  const [idempotencyKey, setIdempotencyKey] = useState(() => generateUUID());

  useEffect(() => {
    const preCustomerId = searchParams.get("customerId");
    if (preCustomerId) {
      customerService
        .get(preCustomerId)
        .then((c) => setSelectedCustomer(c))
        .catch(() => {});
    }
  }, [searchParams]);

  useEffect(() => {
    if (searchParams.get("customerId")) return;
    try {
      const saved = sessionStorage.getItem(DRAFT_STORAGE_KEY);
      if (!saved) return;
      const parsed = JSON.parse(saved);
      if (parsed.services?.length) setServices(parsed.services);
      if (parsed.discountInput !== undefined) setDiscountInput(parsed.discountInput);
      if (parsed.totalAmountInput !== undefined) setTotalAmountInput(parsed.totalAmountInput);
    } catch {
      // Ignore storage errors
    }
  }, [searchParams]);

  useEffect(() => {
    if (createdRepair) return;
    try {
      sessionStorage.setItem(
        DRAFT_STORAGE_KEY,
        JSON.stringify({ services, discountInput, totalAmountInput })
      );
    } catch {
      // Ignore storage errors
    }
  }, [services, discountInput, totalAmountInput, createdRepair]);

  const servicesSubtotal = useMemo(
    () => services.reduce((sum, s) => sum + Number(s.quantity || 1) * Number(s.unit_price || 0), 0),
    [services]
  );

  // Sync Total Amount automatically from services subtotal minus discount unless user typed a custom total
  useEffect(() => {
    if (!totalManuallyEdited) {
      if (servicesSubtotal > 0) {
        const net = Math.max(0, Math.round((servicesSubtotal - Number(discountInput || 0)) * 100) / 100);
        setTotalAmountInput(String(net));
      } else {
        setTotalAmountInput("");
      }
    }
  }, [servicesSubtotal, discountInput, totalManuallyEdited]);

  const handleDiscountChange = (val) => {
    setDiscountInput(val);
    const numericDiscount = Math.max(0, Number(val || 0));
    if (servicesSubtotal > 0) {
      setTotalManuallyEdited(false);
      const net = Math.max(0, Math.round((servicesSubtotal - numericDiscount) * 100) / 100);
      setTotalAmountInput(String(net));
      return;
    }
    const base =
      manualGrossTotal !== null
        ? manualGrossTotal
        : totalAmountInput !== ""
        ? Number(totalAmountInput)
        : 0;
    if (manualGrossTotal === null && totalAmountInput !== "") {
      setManualGrossTotal(base);
    }
    if (base > 0) {
      setTotalManuallyEdited(true);
      const net = Math.max(0, Math.round((base - numericDiscount) * 100) / 100);
      setTotalAmountInput(String(net));
    }
  };

  const handleTotalChange = (val) => {
    setTotalManuallyEdited(true);
    setTotalAmountInput(val);
    if (servicesSubtotal > 0) {
      if (val !== "" && Number(val) < servicesSubtotal) {
        const implied = Math.round((servicesSubtotal - Number(val)) * 100) / 100;
        setDiscountInput(implied > 0 ? String(implied) : "");
      } else {
        setDiscountInput("");
      }
    } else {
      setManualGrossTotal(val !== "" ? Number(val) : null);
      setDiscountInput("");
    }
  };

  const effectiveTotal = totalAmountInput !== "" ? totalAmountInput : String(Math.max(0, servicesSubtotal - Number(discountInput || 0)));
  const grossSubtotal =
    servicesSubtotal > 0
      ? servicesSubtotal
      : manualGrossTotal !== null
      ? manualGrossTotal
      : Number(effectiveTotal || 0) + Math.max(0, Number(discountInput || 0));
  const balanceInfo = useMemo(
    () =>
      calculateBalance({
        agreedAmount: effectiveTotal,
        advanceAmount: paymentFields.amount,
      }),
    [effectiveTotal, paymentFields.amount]
  );

  const validateForm = () => {
    const nextErrors = {};
    if (!selectedCustomer) {
      if (!customerFields.full_name.trim()) nextErrors.full_name = "Customer full name is required";
      const digits = normalizePhone(customerFields.phone);
      if (digits.length < 7 || digits.length > 15) {
        nextErrors.phone = "Enter a valid mobile number (7–15 digits)";
      }
      if (customerFields.alternate_phone) {
        const altDigits = normalizePhone(customerFields.alternate_phone);
        if (altDigits.length < 7 || altDigits.length > 15) {
          nextErrors.alternate_phone = "Alternate number must be 7–15 digits";
        }
      }
    }

    if (!selectedDevice) {
      if (!deviceFields.model_id) nextErrors.model_id = "Select a phone brand and model";
      if (!validateIMEI(deviceFields.imei_1)) nextErrors.imei_1 = "IMEI 1 must be 14–16 digits";
      if (!validateIMEI(deviceFields.imei_2)) nextErrors.imei_2 = "IMEI 2 must be 14–16 digits";
    }

    const validServices = services.filter((s) => s.category_id);
    if (validServices.length === 0) {
      nextErrors.services = "Select at least one repair service";
    }

    if (discountInput !== "" && Number(discountInput) < 0) {
      nextErrors.discount = "Discount cannot be negative";
    } else if (grossSubtotal > 0 && Number(discountInput || 0) > grossSubtotal) {
      nextErrors.discount = "Discount cannot exceed total amount";
    }

    if (paymentFields.amount !== "" && Number(paymentFields.amount) < 0) {
      nextErrors.paid_amount = "Paid amount cannot be negative";
    }

    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const resetAll = () => {
    setSelectedCustomer(null);
    setCustomerFields(EMPTY_CUSTOMER);
    setSelectedDevice(null);
    setDeviceFields(EMPTY_DEVICE);
    setDiscountInput("");
    setManualGrossTotal(null);
    setTotalAmountInput("");
    setTotalManuallyEdited(false);
    setPaymentFields(EMPTY_PAYMENT);
    setErrors({});
    setCreatedRepair(null);
    setIdempotencyKey(generateUUID());
    setServices([
      {
        category_id: "",
        description: "",
        quantity: 1,
        unit_price: "0",
      },
    ]);
    try {
      sessionStorage.removeItem(DRAFT_STORAGE_KEY);
    } catch {
      // Ignore
    }
  };

  const handleSubmit = async (e) => {
    e?.preventDefault();
    if (submitting) return;
    if (!validateForm()) {
      toast.error("Please check the highlighted required fields.");
      return;
    }

    setSubmitting(true);
    try {
      const numericTotal = effectiveTotal !== "" ? Number(effectiveTotal) : 0;
      const payload = {
        customer_id: selectedCustomer ? selectedCustomer.id : undefined,
        customer: selectedCustomer
          ? undefined
          : {
              full_name: customerFields.full_name.trim(),
              phone: customerFields.phone.trim(),
              alternate_phone: customerFields.alternate_phone.trim() || null,
              address: customerFields.address.trim() || null,
            },
        device_id: selectedDevice ? selectedDevice.id : undefined,
        device: selectedDevice
          ? undefined
          : {
              model_id: Number(deviceFields.model_id),
              imei_1: deviceFields.imei_1.trim() || null,
              imei_2: deviceFields.imei_2.trim() || null,
              colour: deviceFields.colour.trim() || null,
            },
        estimated_amount: Math.max(numericTotal, Math.round(grossSubtotal * 100) / 100),
        agreed_amount: numericTotal,
        services: services
          .filter((s) => s.category_id)
          .map((s) => ({
            category_id: Number(s.category_id),
            description: s.description.trim() || null,
            quantity: Number(s.quantity || 1),
            unit_price: Number(s.unit_price || 0),
          })),
        advance_payment:
          paymentFields.amount !== "" && Number(paymentFields.amount) > 0
            ? {
                amount: Number(paymentFields.amount),
                payment_method: paymentFields.payment_method,
                idempotency_key: idempotencyKey,
              }
            : undefined,
      };

      const created = await repairService.create(payload);
      try {
        sessionStorage.removeItem(DRAFT_STORAGE_KEY);
      } catch {
        // Ignore
      }
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["repairs"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboardSummary"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboardActivity"] }),
        queryClient.invalidateQueries({ queryKey: ["customers"] }),
      ]);
      toast.success(`Repair ${created.repair_reference} registered!`);
      setCreatedRepair(created);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to register repair job."));
    } finally {
      setSubmitting(false);
    }
  };

  if (createdRepair) {
    const createdFin = computeRepairDiscount(createdRepair);
    return (
      <div className="nanu-repair-success card">
        <MascotIllustration pose="default" size="md" alt="Repair registered celebration" />
        <div className="nanu-repair-success__badge">
          <CheckCircle2 size={18} />
          <span>Repair Registered Successfully</span>
        </div>
        <h1 className="page-title">{createdRepair.repair_reference}</h1>
        <p className="page-subtitle">
          {createdRepair.customer_name} • {createdRepair.brand_name} {createdRepair.model_name}
        </p>

        {createdRepair.duplicate_device_warning && (
          <div className="nanu-repair-success__warn">{createdRepair.duplicate_device_warning}</div>
        )}

        <div className="nanu-repair-success__summary tabular-nums">
          <div>
            <span>Total Bill</span>
            <strong>{formatCurrency(createdFin.finalTotal)}</strong>
          </div>
          {createdFin.discount > 0 && (
            <div>
              <span>Discount Applied</span>
              <strong className="is-success">− {formatCurrency(createdFin.discount)}</strong>
            </div>
          )}
          <div>
            <span>Paid Amount</span>
            <strong>{formatCurrency(createdRepair.net_paid)}</strong>
          </div>
          <div>
            <span>Balance Due</span>
            <strong>{formatCurrency(createdRepair.balance_due)}</strong>
          </div>
        </div>

        <div className="nanu-repair-success__actions">
          <Button
            type="button"
            variant="primary"
            icon={<Printer size={16} />}
            loading={downloadingBillId === createdRepair.id}
            onClick={() => downloadBill(createdRepair)}
          >
            Print Bill (PDF)
          </Button>
          <Link to={`/repairs/${createdRepair.id}`}>
            <Button variant="secondary">Open Repair Details</Button>
          </Link>
          <Button variant="ghost" onClick={resetAll} icon={<Plus size={16} />}>
            Register Another Repair
          </Button>
        </div>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="nanu-new-repair" noValidate>
      <div className="page-header">
        <div>
          <h1 className="page-title">Register New Repair</h1>
          <p className="page-subtitle">Quick intake for customer, phone model, repair services, and payment.</p>
        </div>
        <Button type="button" variant="ghost" size="sm" onClick={resetAll} icon={<RotateCcw size={15} />}>
          Reset Form
        </Button>
      </div>

      <div className="nanu-new-repair__grid">
        <div className="nanu-new-repair__sections">
          <section className="card nanu-form-section">
            <div className="nanu-form-section__head">
              <span className="nanu-step-num">1</span>
              <h2 className="section-heading">Customer Information</h2>
            </div>
            <CustomerForm
              selectedCustomer={selectedCustomer}
              onSelectCustomer={(c) => {
                setSelectedCustomer(c);
                setSelectedDevice(null);
                setErrors((prev) => ({ ...prev, full_name: undefined, phone: undefined }));
              }}
              onClearCustomer={() => {
                setSelectedCustomer(null);
                setSelectedDevice(null);
              }}
              customerFields={customerFields}
              onChangeField={(field, val) => setCustomerFields((prev) => ({ ...prev, [field]: val }))}
              errors={errors}
            />
          </section>

          <section className="card nanu-form-section">
            <div className="nanu-form-section__head">
              <span className="nanu-step-num">2</span>
              <h2 className="section-heading">Device Information</h2>
            </div>
            <DeviceForm
              customerId={selectedCustomer?.id}
              selectedDeviceId={selectedDevice?.id}
              onSelectExistingDevice={(dev) => setSelectedDevice(dev)}
              deviceFields={deviceFields}
              onChangeField={(field, val) => setDeviceFields((prev) => ({ ...prev, [field]: val }))}
              errors={errors}
            />
          </section>

          <section className="card nanu-form-section">
            <div className="nanu-form-section__head">
              <span className="nanu-step-num">3</span>
              <h2 className="section-heading">Repair Services</h2>
            </div>
            <ServiceSelector services={services} onChange={setServices} error={errors.services} />
          </section>

          <section className="card nanu-form-section">
            <div className="nanu-form-section__head">
              <span className="nanu-step-num">4</span>
              <h2 className="section-heading">Payment</h2>
            </div>

            <div className="grid-2">
              <Input
                label="Discount (₹)"
                type="number"
                min="0"
                step="0.01"
                value={discountInput}
                onChange={(e) => handleDiscountChange(e.target.value)}
                placeholder="0.00"
                error={errors.discount}
              />

              <Input
                label="Total Amount (₹)"
                type="number"
                min="0"
                step="0.01"
                value={totalAmountInput}
                onChange={(e) => handleTotalChange(e.target.value)}
                placeholder={servicesSubtotal ? String(servicesSubtotal) : "0.00"}
              />
            </div>

            <div className="nanu-field">
              <label className="field-label">Auto-Calculated Balance</label>
              <div className="nanu-balance-readonly tabular-nums">
                <span>{balanceInfo.balanceDue < 0 ? "Refund Due" : "Balance Due"}</span>
                <strong className={balanceInfo.balanceDue > 0 ? "is-danger" : "is-success"}>
                  {formatCurrency(Math.abs(balanceInfo.balanceDue))}
                </strong>
              </div>
            </div>

            <PaymentForm
              isInlineAdvance
              values={paymentFields}
              onChangeField={(field, val) => setPaymentFields((p) => ({ ...p, [field]: val }))}
              errors={{ amount: errors.paid_amount }}
            />
          </section>
        </div>

        <div className="nanu-new-repair__aside">
          <RepairSummary
            estimatedAmount={grossSubtotal}
            agreedAmount={effectiveTotal}
            discountAmount={discountInput}
            servicesSubtotal={servicesSubtotal}
            advanceAmount={paymentFields.amount}
            customerName={selectedCustomer?.full_name || customerFields.full_name}
            deviceLabel={
              selectedDevice
                ? `${selectedDevice.brand_name} ${selectedDevice.model_name}`
                : deviceFields.model_id
                ? "Model selected"
                : ""
            }
            servicesCount={services.filter((s) => s.category_id).length}
            submitting={submitting}
            onSubmit={handleSubmit}
          />
        </div>
      </div>
    </form>
  );
}
