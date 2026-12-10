import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { Eye, Pencil, Plus, Printer, Trash2 } from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../hooks/useAuth";
import { useDebounce } from "../../hooks/useDebounce";
import { useCustomers } from "../../hooks/useCustomers";
import { customerService } from "../../services/customerService";
import { extractErrorMessage } from "../../services/apiClient";
import { downloadFile } from "../../utils/downloadFile";
import { formatCurrency } from "../../utils/formatCurrency";
import { SearchBar } from "../../components/common/SearchBar/SearchBar";
import { SearchableSelect } from "../../components/common/SearchableSelect/SearchableSelect";
import { DataTable } from "../../components/common/DataTable/DataTable";
import { Pagination } from "../../components/common/Pagination/Pagination";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { Button } from "../../components/common/Button/Button";
import { Modal } from "../../components/common/Modal/Modal";
import { ConfirmDialog } from "../../components/common/ConfirmDialog/ConfirmDialog";
import { Input } from "../../components/common/Input/Input";
import "./CustomersPage.css";

const EMPTY_FORM = { full_name: "", phone: "", alternate_phone: "", address: "", notes: "" };

const MONTH_OPTIONS = [
  { value: "", label: "All Months" },
  { value: "1", label: "January" },
  { value: "2", label: "February" },
  { value: "3", label: "March" },
  { value: "4", label: "April" },
  { value: "5", label: "May" },
  { value: "6", label: "June" },
  { value: "7", label: "July" },
  { value: "8", label: "August" },
  { value: "9", label: "September" },
  { value: "10", label: "October" },
  { value: "11", label: "November" },
  { value: "12", label: "December" },
];

export function CustomersPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { role } = useAuth();
  const isAuthorized = role === "owner" || role === "employee";

  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounce(search, 300);
  const [page, setPage] = useState(1);

  const [modalOpen, setModalOpen] = useState(false);
  const [editingCustomer, setEditingCustomer] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const currentYear = new Date().getFullYear();
  const [exportMonth, setExportMonth] = useState("");
  const [exportYear, setExportYear] = useState("");
  const [exportingPdf, setExportingPdf] = useState(false);

  const yearOptions = useMemo(() => {
    const years = [];
    for (let y = currentYear; y >= 2024; y -= 1) {
      years.push({ value: String(y), label: String(y) });
    }
    return [{ value: "", label: "All Years" }, ...years];
  }, [currentYear]);

  const { data, isLoading, error } = useCustomers({
    search: debouncedSearch || undefined,
    page,
    page_size: 20,
  });

  const customers = data?.items || [];
  const total = data?.total || 0;

  const openCreateModal = () => {
    setEditingCustomer(null);
    setForm(EMPTY_FORM);
    setModalOpen(true);
  };

  const openEditModal = (customer) => {
    setEditingCustomer(customer);
    setForm({
      full_name: customer.full_name || "",
      phone: customer.phone || "",
      alternate_phone: customer.alternate_phone || "",
      address: customer.address || "",
      notes: customer.notes || "",
    });
    setModalOpen(true);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    if (!form.full_name.trim() || !form.phone.trim()) {
      toast.error("Name and primary mobile number are required.");
      return;
    }
    setSaving(true);
    try {
      const payload = {
        full_name: form.full_name.trim(),
        phone: form.phone.trim(),
        alternate_phone: form.alternate_phone.trim() || null,
        address: form.address.trim() || null,
        notes: form.notes.trim() || null,
      };
      if (editingCustomer) {
        await customerService.update(editingCustomer.id, payload);
        toast.success("Customer updated.");
      } else {
        await customerService.create(payload);
        toast.success("Customer created.");
      }
      await queryClient.invalidateQueries({ queryKey: ["customers"] });
      setModalOpen(false);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to save customer."));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await customerService.remove(deleteTarget.id);
      await queryClient.invalidateQueries({ queryKey: ["customers"] });
      toast.success("Customer moved to Recycle Bin.");
      setDeleteTarget(null);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to delete customer."));
    } finally {
      setDeleting(false);
    }
  };

  const handlePrintPdf = async () => {
    setExportingPdf(true);
    try {
      const response = await customerService.exportPdf({
        month: exportMonth ? Number(exportMonth) : undefined,
        year: exportYear ? Number(exportYear) : undefined,
        search: debouncedSearch || undefined,
      });
      const monthLabel = exportMonth
        ? MONTH_OPTIONS.find((m) => m.value === exportMonth)?.label?.toLowerCase()
        : null;
      const suffix = monthLabel && exportYear
        ? `${monthLabel}-${exportYear}`
        : exportYear
        ? exportYear
        : "all";
      downloadFile(response.data, `nanu-customers-${suffix}.pdf`);
      toast.success("Customer directory PDF downloaded.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to generate customer PDF."));
    } finally {
      setExportingPdf(false);
    }
  };

  const columns = [
    {
      header: "Customer",
      cell: ({ row }) => (
        <div>
          <strong>{row.original.full_name}</strong>
          {row.original.address && <div className="nanu-cell-sub">{row.original.address}</div>}
        </div>
      ),
    },
    {
      header: "Phone",
      cell: ({ row }) => (
        <div>
          <span>{row.original.phone}</span>
          {row.original.alternate_phone && <div className="nanu-cell-sub">Alt: {row.original.alternate_phone}</div>}
        </div>
      ),
    },
    {
      header: "Repairs",
      cell: ({ row }) => <strong className="tabular-nums">{row.original.repair_count}</strong>,
    },
    {
      header: "Outstanding",
      cell: ({ row }) => (
        <strong className={`tabular-nums ${Number(row.original.outstanding_balance) > 0 ? "is-danger" : "is-success"}`}>
          {formatCurrency(row.original.outstanding_balance)}
        </strong>
      ),
    },
    {
      header: "Actions",
      cell: ({ row }) => (
        <div className="nanu-row-actions" onClick={(e) => e.stopPropagation()}>
          <Button variant="ghost" size="sm" onClick={() => navigate(`/customers/${row.original.id}`)} icon={<Eye size={15} />}>
            History
          </Button>
          <Button variant="secondary" size="sm" onClick={() => openEditModal(row.original)} icon={<Pencil size={14} />}>
            Edit
          </Button>
          {isAuthorized && (
            <Button variant="danger" size="sm" onClick={() => setDeleteTarget(row.original)} icon={<Trash2 size={14} />}>
              Delete
            </Button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="nanu-customers-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Customers</h1>
          <p className="page-subtitle">Search customer directory, repair counts, and outstanding balances.</p>
        </div>
        <Button variant="primary" onClick={openCreateModal} icon={<Plus size={16} />}>
          Add Customer
        </Button>
      </div>

      <div className="card card-compact nanu-customers-toolbar">
        <div className="nanu-customers-toolbar__search">
          <SearchBar
            value={search}
            onChange={(val) => {
              setSearch(val);
              setPage(1);
            }}
            placeholder="Search customer by name or mobile number..."
            ariaLabel="Search customers"
          />
        </div>
        <div className="nanu-customers-toolbar__export">
          <div className="nanu-customers-toolbar__select">
            <SearchableSelect
              ariaLabel="Filter PDF by month"
              placeholder="All Months"
              searchPlaceholder="Search month..."
              options={MONTH_OPTIONS}
              value={exportMonth}
              onChange={(val) => {
                setExportMonth(val);
                if (val && !exportYear) {
                  setExportYear(String(currentYear));
                }
              }}
              allowClear={false}
            />
          </div>
          <div className="nanu-customers-toolbar__select">
            <SearchableSelect
              ariaLabel="Filter PDF by year"
              placeholder="All Years"
              searchPlaceholder="Search year..."
              options={yearOptions}
              value={exportYear}
              onChange={(val) => {
                setExportYear(val);
                if (!val) {
                  setExportMonth("");
                }
              }}
              allowClear={false}
            />
          </div>
          <Button
            variant="secondary"
            onClick={handlePrintPdf}
            loading={exportingPdf}
            icon={<Printer size={16} />}
          >
            Print Customer PDF
          </Button>
        </div>
      </div>

      {error ? (
        <div className="card nanu-dash-error">{extractErrorMessage(error)}</div>
      ) : (
        <DataTable
          data={customers}
          columns={columns}
          loading={isLoading}
          onRowClick={(c) => navigate(`/customers/${c.id}`)}
          emptyState={
            <EmptyState
              pose="standing"
              title="No customers found"
              description="Add a new customer or register a repair to automatically create their record."
              action={
                <Button variant="primary" onClick={openCreateModal} icon={<Plus size={16} />}>
                  Add Customer
                </Button>
              }
            />
          }
          renderMobileCard={(c) => (
            <div className="card nanu-mobile-repair-card" onClick={() => navigate(`/customers/${c.id}`)}>
              <div className="nanu-mobile-repair-card__head">
                <strong>{c.full_name}</strong>
                <span className="tabular-nums">{c.repair_count} repairs</span>
              </div>
              <div className="nanu-mobile-repair-card__sub">
                {c.phone} {c.address ? `• ${c.address}` : ""}
              </div>
              <div className="nanu-mobile-repair-card__foot tabular-nums">
                <span>Balance Due</span>
                <strong className={Number(c.outstanding_balance) > 0 ? "is-danger" : "is-success"}>
                  {formatCurrency(c.outstanding_balance)}
                </strong>
              </div>
            </div>
          )}
        />
      )}

      <Pagination page={page} pageSize={20} total={total} onPageChange={setPage} />

      <Modal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        title={editingCustomer ? "Edit Customer" : "Add New Customer"}
      >
        <form onSubmit={handleSave} className="nanu-modal-form">
          <Input
            label="Full Name"
            required
            value={form.full_name}
            onChange={(e) => setForm((p) => ({ ...p, full_name: e.target.value }))}
          />
          <Input
            label="Primary Mobile Number"
            required
            type="tel"
            value={form.phone}
            onChange={(e) => setForm((p) => ({ ...p, phone: e.target.value }))}
          />
          <Input
            label="Alternate Mobile Number"
            type="tel"
            value={form.alternate_phone}
            onChange={(e) => setForm((p) => ({ ...p, alternate_phone: e.target.value }))}
          />
          <Input
            label="Address"
            value={form.address}
            onChange={(e) => setForm((p) => ({ ...p, address: e.target.value }))}
          />
          <Input
            label="Notes"
            as="textarea"
            value={form.notes}
            onChange={(e) => setForm((p) => ({ ...p, notes: e.target.value }))}
          />
          <div className="nanu-modal-actions">
            <Button variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="primary" loading={saving}>Save Customer</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
        title="Move Customer to Recycle Bin?"
        message={`Soft-delete customer "${deleteTarget?.full_name}"? Eligible records can be restored from the Recycle Bin.`}
        confirmLabel="Move to Recycle Bin"
        loading={deleting}
      />
    </div>
  );
}
