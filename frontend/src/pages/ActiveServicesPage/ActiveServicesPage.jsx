import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Eye, IndianRupee, Plus, Printer, RefreshCw } from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../hooks/useAuth";
import { useDebounce } from "../../hooks/useDebounce";
import { useRepairBillDownload } from "../../hooks/useRepairBillDownload";
import { useRepairs } from "../../hooks/useRepairs";
import { repairService } from "../../services/repairService";
import { paymentService } from "../../services/paymentService";
import { extractErrorMessage } from "../../services/apiClient";
import { ALLOWED_STATUS_TRANSITIONS, REPAIR_STATUS_META } from "../../utils/constants";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";
import { generateUUID } from "../../utils/generateUUID";
import { Button } from "../../components/common/Button/Button";
import { DataTable } from "../../components/common/DataTable/DataTable";
import { Pagination } from "../../components/common/Pagination/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge/StatusBadge";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { Modal } from "../../components/common/Modal/Modal";
import { RepairFilters } from "../../components/repairs/RepairFilters/RepairFilters";
import { PaymentForm } from "../../components/repairs/PaymentForm/PaymentForm";
import { Input } from "../../components/common/Input/Input";
import { SearchableSelect } from "../../components/common/SearchableSelect/SearchableSelect";
import "./ActiveServicesPage.css";

const DEFAULT_FILTERS = {
  search: "",
  status: "",
  payment_status: "",
  brand_id: "",
  received_from: "",
  received_to: "",
  sort_by: "newest",
  page: 1,
};

export function ActiveServicesPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { role } = useAuth();
  const isAuthorized = role === "owner" || role === "employee";
  const { downloadingBillId, downloadBill } = useRepairBillDownload();

  const [filters, setFilters] = useState(DEFAULT_FILTERS);
  const debouncedSearch = useDebounce(filters.search, 300);

  const [statusModalRepair, setStatusModalRepair] = useState(null);
  const [nextStatus, setNextStatus] = useState("");
  const [statusNotes, setStatusNotes] = useState("");
  const [savingStatus, setSavingStatus] = useState(false);

  const [payModalRepair, setPayModalRepair] = useState(null);
  const [payFields, setPayFields] = useState({ amount: "", payment_method: "cash", reference_number: "", notes: "" });
  const [payKey, setPayKey] = useState(() => generateUUID());
  const [savingPay, setSavingPay] = useState(false);

  const queryParams = useMemo(
    () => ({
      active_only: true,
      search: debouncedSearch || undefined,
      status: filters.status || undefined,
      payment_status: filters.payment_status || undefined,
      brand_id: filters.brand_id ? Number(filters.brand_id) : undefined,
      received_from: filters.received_from ? `${filters.received_from}T00:00:00+05:30` : undefined,
      received_to: filters.received_to ? `${filters.received_to}T23:59:59+05:30` : undefined,
      sort_by: filters.sort_by,
      page: filters.page,
      page_size: 20,
    }),
    [filters, debouncedSearch]
  );

  const { data, isLoading, error } = useRepairs(queryParams);
  const repairs = data?.items || [];
  const total = data?.total || 0;

  const updateFilters = (patch) => setFilters((prev) => ({ ...prev, ...patch }));

  const openStatusModal = (repair) => {
    const allowed = ALLOWED_STATUS_TRANSITIONS[repair.status] || [];
    setStatusModalRepair(repair);
    setNextStatus(allowed[0] || "");
    setStatusNotes("");
  };

  const handleSaveStatus = async (e) => {
    e.preventDefault();
    if (!statusModalRepair || !nextStatus) return;
    setSavingStatus(true);
    try {
      await repairService.changeStatus(statusModalRepair.id, {
        new_status: nextStatus,
        notes: statusNotes.trim() || null,
        expected_version: statusModalRepair.version,
      });
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["repairs"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboardSummary"] }),
      ]);
      toast.success("Repair status updated.");
      setStatusModalRepair(null);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Failed to update repair status."));
    } finally {
      setSavingStatus(false);
    }
  };

  const handleQuickComplete = async (repair) => {
    try {
      await repairService.changeStatus(repair.id, {
        new_status: "completed",
        notes: "Marked as completed from Active Services",
        expected_version: repair.version,
      });
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["repairs"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboardSummary"] }),
      ]);
      toast.success(`${repair.repair_reference} marked as Completed.`);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to mark as completed."));
    }
  };

  const openPayModal = (repair) => {
    setPayModalRepair(repair);
    setPayFields({
      amount: Number(repair.balance_due) > 0 ? String(repair.balance_due) : "",
      payment_method: "cash",
      reference_number: "",
      notes: "",
    });
    setPayKey(generateUUID());
  };

  const handleSavePayment = async (e) => {
    e.preventDefault();
    if (!payModalRepair || savingPay) return;
    if (!payFields.amount || Number(payFields.amount) <= 0) {
      toast.error("Enter a valid payment amount greater than ₹0.");
      return;
    }
    setSavingPay(true);
    try {
      await paymentService.create({
        repair_id: payModalRepair.id,
        amount: Number(payFields.amount),
        payment_method: payFields.payment_method,
        reference_number: payFields.reference_number.trim() || null,
        notes: payFields.notes.trim() || null,
        idempotency_key: payKey,
      });
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["repairs"] }),
        queryClient.invalidateQueries({ queryKey: ["payments"] }),
        queryClient.invalidateQueries({ queryKey: ["dashboardSummary"] }),
      ]);
      toast.success("Payment recorded.");
      setPayModalRepair(null);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to record payment."));
    } finally {
      setSavingPay(false);
    }
  };

  const columns = [
    {
      header: "Reference",
      cell: ({ row }) => (
        <div>
          <strong>{row.original.repair_reference}</strong>
          <div className="nanu-cell-sub">{formatDate(row.original.received_at)}</div>
        </div>
      ),
    },
    {
      header: "Customer",
      cell: ({ row }) => (
        <div>
          <strong>{row.original.customer_name}</strong>
          <div className="nanu-cell-sub">{row.original.customer_phone}</div>
        </div>
      ),
    },
    {
      header: "Device",
      cell: ({ row }) => (
        <div>
          <span>
            {row.original.brand_name} {row.original.model_name}
          </span>
          <div className="nanu-cell-sub">{row.original.masked_imei_1 || "No IMEI"}</div>
        </div>
      ),
    },
    {
      header: "Repair Status",
      cell: ({ row }) => <StatusBadge type="repair" value={row.original.status} />,
    },
    {
      header: "Payment",
      cell: ({ row }) => (
        <div>
          <StatusBadge type="payment" value={row.original.payment_status} />
          <div className="nanu-cell-sub tabular-nums">Due: {formatCurrency(row.original.balance_due)}</div>
        </div>
      ),
    },
    {
      header: "Actions",
      cell: ({ row }) => {
        const r = row.original;
        const canComplete = r.status === "in_progress";
        return (
          <div className="nanu-row-actions" onClick={(e) => e.stopPropagation()}>
            <Button variant="ghost" size="sm" onClick={() => navigate(`/repairs/${r.id}`)} icon={<Eye size={15} />}>
              View
            </Button>
            <Button
              variant="secondary"
              size="sm"
              loading={downloadingBillId === r.id}
              onClick={() => downloadBill(r)}
              icon={<Printer size={14} />}
            >
              Print Bill
            </Button>
            {(ALLOWED_STATUS_TRANSITIONS[r.status] || []).length > 0 && (
              <Button variant="secondary" size="sm" onClick={() => openStatusModal(r)} icon={<RefreshCw size={14} />}>
                Status
              </Button>
            )}
            {isAuthorized && (
              <Button variant="secondary" size="sm" onClick={() => openPayModal(r)} icon={<IndianRupee size={14} />}>
                Pay
              </Button>
            )}
            {canComplete && (
              <Button variant="primary" size="sm" onClick={() => handleQuickComplete(r)} icon={<CheckCircle2 size={14} />}>
                Complete
              </Button>
            )}
          </div>
        );
      },
    },
  ];

  return (
    <div className="nanu-active-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Active Services</h1>
          <p className="page-subtitle">Repairs currently in progress awaiting completion.</p>
        </div>
        <Link to="/repairs/new">
          <Button variant="primary" icon={<Plus size={16} />}>
            Add New Repair
          </Button>
        </Link>
      </div>

      <RepairFilters
        filters={filters}
        onChange={updateFilters}
        onReset={() => setFilters(DEFAULT_FILTERS)}
        showStatusFilter={false}
      />

      {error ? (
        <div className="card nanu-dash-error">{extractErrorMessage(error)}</div>
      ) : (
        <DataTable
          data={repairs}
          columns={columns}
          loading={isLoading}
          onRowClick={(r) => navigate(`/repairs/${r.id}`)}
          emptyState={
            <EmptyState
              pose="standing"
              title="No active repairs match your filters"
              description="Register a new repair job or clear your current search filters."
              action={
                <Link to="/repairs/new">
                  <Button variant="primary" icon={<Plus size={16} />}>
                    Register Repair
                  </Button>
                </Link>
              }
            />
          }
          renderMobileCard={(r) => (
            <div className="card nanu-mobile-repair-card" onClick={() => navigate(`/repairs/${r.id}`)}>
              <div className="nanu-mobile-repair-card__head">
                <strong>{r.repair_reference}</strong>
                <StatusBadge type="repair" value={r.status} />
              </div>
              <div className="nanu-mobile-repair-card__title">
                {r.customer_name} • {r.customer_phone}
              </div>
              <div className="nanu-mobile-repair-card__sub">
                {r.brand_name} {r.model_name} • {(r.services || []).map((s) => s.category_name).join(", ") || formatDate(r.received_at)}
              </div>
              <div className="nanu-mobile-repair-card__foot tabular-nums">
                <StatusBadge type="payment" value={r.payment_status} />
                <span>Due: <strong>{formatCurrency(r.balance_due)}</strong></span>
              </div>
              <div className="nanu-mobile-repair-card__actions" onClick={(e) => e.stopPropagation()}>
                <Button variant="secondary" size="sm" onClick={() => openStatusModal(r)}>
                  Update Status
                </Button>
                {isAuthorized && (
                  <Button variant="primary" size="sm" onClick={() => openPayModal(r)}>
                    Record Payment
                  </Button>
                )}
                <Button
                  variant="secondary"
                  size="sm"
                  loading={downloadingBillId === r.id}
                  onClick={() => downloadBill(r)}
                  icon={<Printer size={14} />}
                >
                  Print Bill
                </Button>
              </div>
            </div>
          )}
        />
      )}

      <Pagination
        page={filters.page}
        pageSize={20}
        total={total}
        onPageChange={(nextPage) => updateFilters({ page: nextPage })}
      />

      <Modal
        open={Boolean(statusModalRepair)}
        onClose={() => setStatusModalRepair(null)}
        title={`Update Status — ${statusModalRepair?.repair_reference || ""}`}
      >
        <form onSubmit={handleSaveStatus} className="nanu-modal-form">
          <SearchableSelect
            label="Next Repair Status"
            placeholder="Select next status..."
            searchPlaceholder="Search status..."
            options={(ALLOWED_STATUS_TRANSITIONS[statusModalRepair?.status] || []).map((st) => ({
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
            placeholder="Reason or technician update"
          />
          <div className="nanu-modal-actions">
            <Button variant="secondary" onClick={() => setStatusModalRepair(null)}>
              Cancel
            </Button>
            <Button type="submit" variant="primary" loading={savingStatus}>
              Save Status
            </Button>
          </div>
        </form>
      </Modal>

      <Modal
        open={Boolean(payModalRepair)}
        onClose={() => setPayModalRepair(null)}
        title={`Record Payment — ${payModalRepair?.repair_reference || ""}`}
        subtitle={`Remaining Balance: ${formatCurrency(payModalRepair?.balance_due)}`}
      >
        <form onSubmit={handleSavePayment} className="nanu-modal-form">
          <PaymentForm
            values={payFields}
            onChangeField={(field, val) => setPayFields((p) => ({ ...p, [field]: val }))}
          />
          <div className="nanu-modal-actions">
            <Button variant="secondary" onClick={() => setPayModalRepair(null)}>
              Cancel
            </Button>
            <Button type="submit" variant="primary" loading={savingPay}>
              Save Payment
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
