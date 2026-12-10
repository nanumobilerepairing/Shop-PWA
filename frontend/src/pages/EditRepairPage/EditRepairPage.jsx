import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Save } from "lucide-react";
import toast from "react-hot-toast";
import { useRepairDetail } from "../../hooks/useRepairs";
import { repairService } from "../../services/repairService";
import { extractErrorMessage } from "../../services/apiClient";
import { computeRepairDiscount } from "../../utils/calculateBalance";
import { formatCurrency } from "../../utils/formatCurrency";
import { ServiceSelector } from "../../components/repairs/ServiceSelector/ServiceSelector";
import { Input } from "../../components/common/Input/Input";
import { Button } from "../../components/common/Button/Button";
import { Skeleton } from "../../components/common/Skeleton/Skeleton";
import "./EditRepairPage.css";

export function EditRepairPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { data: repair, isLoading, error } = useRepairDetail(id);

  const [totalAmountInput, setTotalAmountInput] = useState("");
  const [discountInput, setDiscountInput] = useState("");
  const [services, setServices] = useState([]);
  const [initialized, setInitialized] = useState(false);
  const [saving, setSaving] = useState(false);

  const servicesSubtotal = useMemo(
    () => services.reduce((sum, s) => sum + Number(s.quantity || 1) * Number(s.unit_price || 0), 0),
    [services]
  );

  useEffect(() => {
    if (repair && !initialized) {
      const fin = computeRepairDiscount(repair);
      setTotalAmountInput(String(fin.subtotal));
      setDiscountInput(fin.discount > 0 ? String(fin.discount) : "");
      setServices(
        (repair.services || []).map((s) => ({
          category_id: String(s.category_id),
          description: s.description || "",
          quantity: s.quantity,
          unit_price: String(s.unit_price),
        }))
      );
      setInitialized(true);
    }
  }, [repair, initialized]);

  const handleServicesChange = (nextServices) => {
    setServices(nextServices);
    const nextSub = nextServices.reduce(
      (sum, s) => sum + Number(s.quantity || 1) * Number(s.unit_price || 0),
      0
    );
    if (nextSub > 0) {
      setTotalAmountInput(String(Math.round(nextSub * 100) / 100));
    }
  };

  const numericGross =
    totalAmountInput !== "" ? Math.max(0, Math.round(Number(totalAmountInput) * 100) / 100) : servicesSubtotal;
  const numericDiscount = Math.max(0, Number(discountInput || 0));
  const netPayableAmount = Math.max(0, Math.round((numericGross - numericDiscount) * 100) / 100);

  if (isLoading || !initialized) {
    return (
      <div className="nanu-edit-loading">
        <Skeleton height={60} />
        <Skeleton height={240} />
      </div>
    );
  }

  if (error || !repair) {
    return (
      <div className="card">
        <p className="field-error">{extractErrorMessage(error, "Unable to load repair.")}</p>
      </div>
    );
  }

  const handleSubmit = async (e) => {
    e.preventDefault();
    const validServices = services.filter((s) => s.category_id);
    if (validServices.length === 0) {
      toast.error("At least one repair service is required.");
      return;
    }

    setSaving(true);
    try {
      if (numericDiscount > numericGross) {
        toast.error("Discount cannot exceed total amount.");
        setSaving(false);
        return;
      }
      await repairService.update(repair.id, {
        estimated_amount: numericGross,
        agreed_amount: netPayableAmount,
        services: validServices.map((s) => ({
          category_id: Number(s.category_id),
          description: s.description.trim() || null,
          quantity: Number(s.quantity || 1),
          unit_price: Number(s.unit_price || 0),
        })),
        expected_version: repair.version,
      });
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["repair", id] }),
        queryClient.invalidateQueries({ queryKey: ["repairs"] }),
      ]);
      toast.success("Repair details updated.");
      navigate(`/repairs/${repair.id}`);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to update repair."));
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="nanu-edit-repair">
      <div className="page-header">
        <div>
          <Link to={`/repairs/${repair.id}`} className="nanu-back-link">
            <ArrowLeft size={15} /> Back to {repair.repair_reference}
          </Link>
          <h1 className="page-title">Edit Repair — {repair.repair_reference}</h1>
          <p className="page-subtitle">
            {repair.customer_name} • {repair.brand_name} {repair.model_name} (Payment history is preserved)
          </p>
        </div>
        <Button type="submit" variant="primary" loading={saving} icon={<Save size={16} />}>
          Save Changes
        </Button>
      </div>

      <div className="card nanu-edit-card">
        <ServiceSelector services={services} onChange={handleServicesChange} />

        <div className="grid-2">
          <Input
            label="Total Amount (₹)"
            type="number"
            min="0"
            step="0.01"
            value={totalAmountInput}
            onChange={(e) => setTotalAmountInput(e.target.value)}
            placeholder={servicesSubtotal ? String(servicesSubtotal) : "0.00"}
          />
          <Input
            label="Discount (₹)"
            type="number"
            min="0"
            step="0.01"
            value={discountInput}
            onChange={(e) => setDiscountInput(e.target.value)}
            placeholder="0.00"
          />
        </div>

        <div className="nanu-field">
          <label className="field-label">Net Payable Amount</label>
          <div className="nanu-balance-readonly tabular-nums">
            <span>Payable Total after Discount</span>
            <strong>{formatCurrency(netPayableAmount)}</strong>
          </div>
        </div>
      </div>
    </form>
  );
}
