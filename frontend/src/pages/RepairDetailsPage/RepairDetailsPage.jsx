import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  IndianRupee,
  Pencil,
  Printer,
  RefreshCw,
  RotateCcw,
  Trash2,
} from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../hooks/useAuth";
import { useRepairBillDownload } from "../../hooks/useRepairBillDownload";
import { useRepairDetail } from "../../hooks/useRepairs";
import { repairService } from "../../services/repairService";
import { paymentService } from "../../services/paymentService";
import { extractErrorMessage } from "../../services/apiClient";
import { ALLOWED_STATUS_TRANSITIONS, REPAIR_STATUS_META } from "../../utils/constants";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";
import { computeRepairDiscount } from "../../utils/calculateBalance";
import { generateUUID } from "../../utils/generateUUID";
import { Button } from "../../components/common/Button/Button";
import { StatusBadge } from "../../components/common/StatusBadge/StatusBadge";
import { Skeleton } from "../../components/common/Skeleton/Skeleton";
import { Modal } from "../../components/common/Modal/Modal";
import { ConfirmDialog } from "../../components/common/ConfirmDialog/ConfirmDialog";
import { Input } from "../../components/common/Input/Input";
import { SearchableSelect } from "../../components/common/SearchableSelect/SearchableSelect";
import { RepairTimeline } from "../../components/repairs/RepairTimeline/RepairTimeline";
import { PaymentForm } from "../../components/repairs/PaymentForm/PaymentForm";
import "./RepairDetailsPage.css";

export function RepairDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { role } = useAuth();
  const isAuthorized = role === "owner" || role === "employee";
  const { downloadingBillId, downloadBill } = useRepairBillDownload();

  const { data: repair, isLoading, error } = useRepairDetail(id);
  const { data: history = [] } = useQuery({
    queryKey: ["repairHistory", id],
    queryFn: () => repairService.getHistory(id),
    enabled: Boolean(id),
  });
  const { data: payments = [] } = useQuery({
    queryKey: ["repairPayments", id],
    queryFn: () => repairService.getPayments(id),
    enabled: Boolean(id && isAuthorized),
  });

  const [statusModalOpen, setStatusModalOpen] = useState(false);
  const [nextStatus, setNextStatus] = useState("");
  const [statusNotes, setStatusNotes] = useState("");
  const [savingStatus, setSavingStatus] = useState(false);

  const [payModalOpen, setPayModalOpen] = useState(false);
  const [payFields, setPayFields] = useState({ amount: "", payment_method: "cash", reference_number: "", notes: "" });
  const [payKey, setPayKey] = useState(() => generateUUID());
  const [savingPay, setSavingPay] = useState(false);

  const [refundTarget, setRefundTarget] = useState(null);
  const [refundFields, setRefundFields] = useState({ amount: "", payment_method: "cash", reference_number: "", notes: "" });
  const [refundKey, setRefundKey] = useState(() => generateUUID());
  const [savingRefund, setSavingRefund] = useState(false);

  const [deleteConfirmOpen, setDeleteConfirmOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const refreshAll = async () => {
    await Promise.all([
      queryClient.invalidateQueries({ queryKey: ["repair", id] }),
      queryClient.invalidateQueries({ queryKey: ["repairHistory", id] }),
      queryClient.invalidateQueries({ queryKey: ["repairPayments", id] }),
      queryClient.invalidateQueries({ queryKey: ["repairs"] }),
      queryClient.invalidateQueries({ queryKey: ["payments"] }),
      queryClient.invalidateQueries({ queryKey: ["dashboardSummary"] }),
    ]);
  };

  if (isLoading) {
    return (
      <div className="nanu-details-loading">
        <Skeleton height={80} radius="var(--radius-lg)" />
        <Skeleton height={220} radius="var(--radius-lg)" />
      </div>
    );
  }

  if (error || !repair) {
    return (
      <div className="card">
        <p className="field-error">{extractErrorMessage(error, "Repair record not found.")}</p>
        <div style={{ marginTop: 14 }}>
          <Link to="/repairs/active">
            <Button variant="secondary" icon={<ArrowLeft size={16} />}>
              Back to Active Services
            </Button>
          </Link>
        </div>
      </div>
    );
  }

  const allowedTransitions = ALLOWED_STATUS_TRANSITIONS[repair.status] || [];

  const handleOpenStatus = () => {
    setNextStatus(allowedTransitions[0] || "");
    setStatusNotes("");
    setStatusModalOpen(true);
  };

  const handleSaveStatus = async (e) => {
    e.preventDefault();
    if (!nextStatus) return;
    setSavingStatus(true);
    try {
      await repairService.changeStatus(repair.id, {
        new_status: nextStatus,
        notes: statusNotes.trim() || null,
        expected_version: repair.version,
      });
      await refreshAll();
      toast.success("Status updated.");
      setStatusModalOpen(false);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to update status."));
    } finally {
      setSavingStatus(false);
    }
  };

  const handleOpenPay = () => {
    setPayFields({
      amount: Number(repair.balance_due) > 0 ? String(repair.balance_due) : "",
      payment_method: "cash",
      reference_number: "",
      notes: "",
    });
    setPayKey(generateUUID());
    setPayModalOpen(true);
  };

  const handleSavePay = async (e) => {
    e.preventDefault();
    if (!payFields.amount || Number(payFields.amount) <= 0) {
      toast.error("Enter a valid amount greater than ₹0.");
      return;
    }
    setSavingPay(true);
    try {
      await paymentService.create({
        repair_id: repair.id,
        amount: Number(payFields.amount),
        payment_method: payFields.payment_method,
        reference_number: payFields.reference_number.trim() || null,
        notes: payFields.notes.trim() || null,
        idempotency_key: payKey,
      });
      await refreshAll();
      toast.success("Payment recorded.");
      setPayModalOpen(false);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to record payment."));
    } finally {
      setSavingPay(false);
    }
  };

  const handleOpenRefund = (payment) => {
    setRefundTarget(payment);
    setRefundFields({
      amount: String(payment.amount),
      payment_method: payment.payment_method || "cash",
      reference_number: "",
      notes: "",
    });
    setRefundKey(generateUUID());
  };

  const handleSaveRefund = async (e) => {
    e.preventDefault();
    if (!refundTarget) return;
    if (!refundFields.notes.trim() || refundFields.notes.trim().length < 3) {
      toast.error("Please enter a reason (at least 3 characters) for the refund.");
      return;
    }
    setSavingRefund(true);
    try {
      await paymentService.refund(refundTarget.id, {
        amount: Number(refundFields.amount),
        payment_method: refundFields.payment_method,
        reference_number: refundFields.reference_number.trim() || null,
        notes: refundFields.notes.trim(),
        idempotency_key: refundKey,
      });
      await refreshAll();
      toast.success("Refund recorded.");
      setRefundTarget(null);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to process refund."));
    } finally {
      setSavingRefund(false);
    }
  };

  const handleSoftDelete = async () => {
    setDeleting(true);
    try {
      await repairService.remove(repair.id);
      await queryClient.invalidateQueries({ queryKey: ["repairs"] });
      toast.success("Repair moved to Recycle Bin.");
      navigate("/repairs/active", { replace: true });
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to delete repair."));
    } finally {
      setDeleting(false);
      setDeleteConfirmOpen(false);
    }
  };

  return (
    <div className="nanu-repair-details">
      <div className="page-header">
        <div>
          <Link to="/repairs/active" className="nanu-back-link">
            <ArrowLeft size={15} /> Back to Repairs
          </Link>
          <div className="nanu-details-title-row">
            <h1 className="page-title">{repair.repair_reference}</h1>
            <StatusBadge type="repair" value={repair.status} />
            {isAuthorized && <StatusBadge type="payment" value={repair.payment_status} />}
          </div>
          <p className="page-subtitle">
            Received {formatDate(repair.received_at, { includeTime: true })}
          </p>
        </div>

        <div className="page-actions">
          <Button
            variant="secondary"
            loading={downloadingBillId === repair.id}
            onClick={() => downloadBill(repair)}
            icon={<Printer size={15} />}
          >
            Print Bill
          </Button>
          {allowedTransitions.length > 0 && (
            <Button variant="secondary" onClick={handleOpenStatus} icon={<RefreshCw size={15} />}>
              Change Status
            </Button>
          )}
          {isAuthorized && (
            <Button variant="primary" onClick={handleOpenPay} icon={<IndianRupee size={15} />}>
              Record Payment
            </Button>
          )}
          <Link to={`/repairs/${repair.id}/edit`}>
            <Button variant="secondary" icon={<Pencil size={15} />}>
              Edit
            </Button>
          </Link>
          {isAuthorized && (
            <Button variant="danger" onClick={() => setDeleteConfirmOpen(true)} icon={<Trash2 size={15} />}>
              Delete
            </Button>
          )}
        </div>
      </div>

      {isAuthorized && Number(repair.balance_due) !== 0 && (
        <div
          className={`nanu-balance-callout ${
            Number(repair.balance_due) < 0 ? "is-overpaid" : "is-due"
          }`}
        >
          <span>
            {Number(repair.balance_due) < 0
              ? "Overpayment / Refund Due on this Repair:"
              : "Outstanding Balance Due:"}
          </span>
          <strong className="tabular-nums">{formatCurrency(Math.abs(Number(repair.balance_due)))}</strong>
        </div>
      )}

      <div className="grid-2">
        <div className="card nanu-detail-card">
          <h3 className="section-heading">Customer Information</h3>
          <div className="nanu-detail-rows">
            <div>
              <span>Name</span>
              <Link to={`/customers/${repair.customer_id}`} className="nanu-detail-link">
                <strong>{repair.customer_name}</strong>
              </Link>
            </div>
            <div>
              <span>Phone</span>
              <strong>{repair.customer_phone}</strong>
            </div>
          </div>
        </div>

        <div className="card nanu-detail-card">
          <h3 className="section-heading">Device Information</h3>
          <div className="nanu-detail-rows">
            <div>
              <span>Brand &amp; Model</span>
              <strong>{repair.brand_name} {repair.model_name}</strong>
            </div>
            <div>
              <span>IMEI 1</span>
              <strong className="tabular-nums">{repair.imei_1 || "Not provided"}</strong>
            </div>
            <div>
              <span>Colour</span>
              <strong>{repair.device_colour || "—"}</strong>
            </div>
          </div>
        </div>
      </div>

      <div className="card nanu-detail-card">
        <h3 className="section-heading">Repair Services</h3>
        <div className="nanu-services-breakdown">
          {repair.services.map((s) => (
            <div key={s.id} className="nanu-services-breakdown__row tabular-nums">
              <div>
                <strong>{s.category_name}</strong>
                {s.description && <span className="nanu-cell-sub"> — {s.description}</span>}
              </div>
              <span>
                {s.quantity} × {formatCurrency(s.unit_price)} ={" "}
                <strong>{formatCurrency(Number(s.quantity) * Number(s.unit_price))}</strong>
              </span>
            </div>
          ))}
          {(() => {
            const discInfo = computeRepairDiscount(repair);
            if (discInfo.discount <= 0) return null;
            return (
              <div className="nanu-services-breakdown__row tabular-nums">
                <div>
                  <strong>Discount Applied</strong>
                  <span className="nanu-cell-sub"> (Subtotal: {formatCurrency(discInfo.subtotal)})</span>
                </div>
                <strong className="is-success">− {formatCurrency(discInfo.discount)}</strong>
              </div>
            );
          })()}
        </div>
      </div>

      <div className="card nanu-detail-card">
        <h3 className="section-heading">Repair Progress Timeline</h3>
        <RepairTimeline currentStatus={repair.status} history={history} />
      </div>

      {isAuthorized && (
        <div className="card nanu-detail-card">
          <div className="nanu-detail-card__head">
            <h3 className="section-heading">Payment Ledger</h3>
            <div className="nanu-ledger-totals tabular-nums">
              <span>Agreed/Est: <strong>{formatCurrency(repair.agreed_amount ?? repair.estimated_amount ?? 0)}</strong></span>
              <span>Net Paid: <strong className="is-success">{formatCurrency(repair.net_paid)}</strong></span>
              <span>Balance: <strong>{formatCurrency(repair.balance_due)}</strong></span>
            </div>
          </div>

          {payments.length === 0 ? (
            <p className="field-hint">No payment transactions recorded yet.</p>
          ) : (
            <div className="nanu-ledger-list">
              {payments.map((p) => (
                <div key={p.id} className="nanu-ledger-item">
                  <div>
                    <div className="nanu-ledger-item__title">
                      <span className={`nanu-tx-tag nanu-tx-tag--${p.transaction_type}`}>
                        {p.transaction_type === "refund" ? "Refund" : "Receipt"}
                      </span>
                      <strong>{p.payment_method.toUpperCase()}</strong>
                      {p.reference_number && <span className="nanu-cell-sub"> • Ref: {p.reference_number}</span>}
                    </div>
                    <div className="nanu-cell-sub">
                      {formatDate(p.paid_at, { includeTime: true })}
                      {p.notes ? ` • ${p.notes}` : ""}
                    </div>
                  </div>
                  <div className="nanu-ledger-item__right">
                    <strong className={`tabular-nums ${p.transaction_type === "refund" ? "is-danger" : "is-success"}`}>
                      {p.transaction_type === "refund" ? "−" : "+"}
                      {formatCurrency(p.amount)}
                    </strong>
                    {p.transaction_type === "receipt" && Number(repair.net_paid) > 0 && (
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => handleOpenRefund(p)}
                        icon={<RotateCcw size={14} />}
                      >
                        Refund
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      <Modal
        open={statusModalOpen}
        onClose={() => setStatusModalOpen(false)}
        title="Change Repair Status"
      >
        <form onSubmit={handleSaveStatus} className="nanu-modal-form">
          <SearchableSelect
            label="Next Status"
            placeholder="Select next status..."
            searchPlaceholder="Search status..."
            options={allowedTransitions.map((st) => ({
              value: st,
              label: REPAIR_STATUS_META[st]?.label || st,
            }))}
            value={nextStatus}
            onChange={(val) => setNextStatus(val)}
            allowClear={false}
          />
          <Input
            label="Notes / Remarks (Optional)"
            as="textarea"
            value={statusNotes}
            onChange={(e) => setStatusNotes(e.target.value)}
            placeholder="Reason or update notes"
          />
          <div className="nanu-modal-actions">
            <Button variant="secondary" onClick={() => setStatusModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="primary" loading={savingStatus}>Update Status</Button>
          </div>
        </form>
      </Modal>

      <Modal
        open={payModalOpen}
        onClose={() => setPayModalOpen(false)}
        title="Record Payment Receipt"
        subtitle={`Remaining Balance: ${formatCurrency(repair.balance_due)}`}
      >
        <form onSubmit={handleSavePay} className="nanu-modal-form">
          <PaymentForm
            values={payFields}
            onChangeField={(f, v) => setPayFields((p) => ({ ...p, [f]: v }))}
          />
          <div className="nanu-modal-actions">
            <Button variant="secondary" onClick={() => setPayModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="primary" loading={savingPay}>Save Payment</Button>
          </div>
        </form>
      </Modal>

      <Modal
        open={Boolean(refundTarget)}
        onClose={() => setRefundTarget(null)}
        title="Issue Payment Refund"
        subtitle={`Original receipt: ${formatCurrency(refundTarget?.amount)}`}
      >
        <form onSubmit={handleSaveRefund} className="nanu-modal-form">
          <PaymentForm
            isRefund
            values={refundFields}
            onChangeField={(f, v) => setRefundFields((p) => ({ ...p, [f]: v }))}
          />
          <div className="nanu-modal-actions">
            <Button variant="secondary" onClick={() => setRefundTarget(null)}>Cancel</Button>
            <Button type="submit" variant="danger" loading={savingRefund}>Confirm Refund</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={deleteConfirmOpen}
        onClose={() => setDeleteConfirmOpen(false)}
        onConfirm={handleSoftDelete}
        title="Move Repair to Recycle Bin?"
        message={`This will soft-delete ${repair.repair_reference}. You can restore it from the Recycle Bin within the retention window.`}
        confirmLabel="Move to Recycle Bin"
        loading={deleting}
      />
    </div>
  );
}
