import { useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { Columns3, Download, Eye, Pencil, Printer } from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../hooks/useAuth";
import { useDebounce } from "../../hooks/useDebounce";
import { useRepairs } from "../../hooks/useRepairs";
import { useRepairBillDownload } from "../../hooks/useRepairBillDownload";
import { reportService } from "../../services/reportService";
import { extractErrorMessage } from "../../services/apiClient";
import { downloadFile } from "../../utils/downloadFile";
import { computeRepairDiscount } from "../../utils/calculateBalance";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";
import { RepairFilters } from "../../components/repairs/RepairFilters/RepairFilters";
import { DataTable } from "../../components/common/DataTable/DataTable";
import { Pagination } from "../../components/common/Pagination/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge/StatusBadge";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { Button } from "../../components/common/Button/Button";
import "./AllRecordsPage.css";

export function AllRecordsPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const { role } = useAuth();
  const isAuthorized = role === "owner" || role === "employee";

  const [visibleCols, setVisibleCols] = useState({
    imei: true,
    agreed: true,
    balance: true,
  });
  const [showColPicker, setShowColPicker] = useState(false);
  const [exporting, setExporting] = useState(false);
  const { downloadingBillId, downloadBill } = useRepairBillDownload();

  const filters = useMemo(
    () => ({
      search: searchParams.get("search") || "",
      status: searchParams.get("status") || "",
      payment_status: searchParams.get("payment_status") || "",
      brand_id: searchParams.get("brand_id") || "",
      received_from: searchParams.get("received_from") || "",
      received_to: searchParams.get("received_to") || "",
      sort_by: searchParams.get("sort_by") || "newest",
      page: Number(searchParams.get("page") || 1),
    }),
    [searchParams]
  );

  const debouncedSearch = useDebounce(filters.search, 300);

  const updateFilters = (patch) => {
    const next = { ...filters, ...patch };
    const params = new URLSearchParams();
    Object.entries(next).forEach(([key, val]) => {
      if (val !== "" && val !== null && val !== undefined && !(key === "page" && val === 1) && !(key === "sort_by" && val === "newest")) {
        params.set(key, String(val));
      }
    });
    setSearchParams(params);
  };

  const queryParams = useMemo(
    () => ({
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

  const handleExport = async (format) => {
    setExporting(true);
    try {
      const response = await reportService.exportReport({
        format,
        search: debouncedSearch || undefined,
        status: filters.status || undefined,
        payment_status: filters.payment_status || undefined,
        brand_id: filters.brand_id ? Number(filters.brand_id) : undefined,
        received_from: filters.received_from ? `${filters.received_from}T00:00:00+05:30` : undefined,
        received_to: filters.received_to ? `${filters.received_to}T23:59:59+05:30` : undefined,
      });
      const ext = format === "excel" ? "xlsx" : format;
      downloadFile(response.data, `nanu-repairs.${ext}`);
      toast.success(`Exported ${format.toUpperCase()} report.`);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to export filtered records."));
    } finally {
      setExporting(false);
    }
  };

  const columns = useMemo(() => {
    const cols = [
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
            <span>{row.original.brand_name} {row.original.model_name}</span>
            {visibleCols.imei && <div className="nanu-cell-sub">{row.original.masked_imei_1 || "No IMEI"}</div>}
          </div>
        ),
      },
      {
        header: "Status",
        cell: ({ row }) => <StatusBadge type="repair" value={row.original.status} />,
      },
    ];

    if (visibleCols.agreed) {
      cols.push({
        header: "Amount",
        cell: ({ row }) => {
          const discInfo = computeRepairDiscount(row.original);
          return (
            <div className="tabular-nums">
              <span>{formatCurrency(discInfo.finalTotal)}</span>
              {discInfo.discount > 0 && (
                <div className="nanu-cell-sub">Disc: −{formatCurrency(discInfo.discount)}</div>
              )}
            </div>
          );
        },
      });
    }
    if (visibleCols.balance) {
      cols.push({
        header: "Payment",
        cell: ({ row }) => (
          <div>
            <StatusBadge type="payment" value={row.original.payment_status} />
            <div className="nanu-cell-sub tabular-nums">Due: {formatCurrency(row.original.balance_due)}</div>
          </div>
        ),
      });
    }

    cols.push({
      header: "Actions",
      cell: ({ row }) => (
        <div className="nanu-row-actions" onClick={(e) => e.stopPropagation()}>
          <Button variant="ghost" size="sm" onClick={() => navigate(`/repairs/${row.original.id}`)} icon={<Eye size={15} />}>
            View
          </Button>
          <Button variant="secondary" size="sm" onClick={() => navigate(`/repairs/${row.original.id}/edit`)} icon={<Pencil size={14} />}>
            Edit
          </Button>
          <Button
            variant="secondary"
            size="sm"
            loading={downloadingBillId === row.original.id}
            onClick={() => downloadBill(row.original)}
            icon={<Printer size={14} />}
          >
            Print Bill
          </Button>
        </div>
      ),
    });
    return cols;
  }, [visibleCols, navigate, downloadingBillId, downloadBill]);

  return (
    <div className="nanu-records-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">All Repair Records</h1>
          <p className="page-subtitle">Complete searchable repair archive across active, completed, delivered, and cancelled jobs.</p>
        </div>
        <div className="page-actions">
          <div className="nanu-col-picker-wrap">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setShowColPicker((s) => !s)}
              icon={<Columns3 size={15} />}
            >
              Columns
            </Button>
            {showColPicker && (
              <div className="nanu-col-picker card">
                {Object.entries(visibleCols).map(([key, val]) => (
                  <label key={key} className="nanu-col-picker__item">
                    <input
                      type="checkbox"
                      checked={val}
                      onChange={(e) => setVisibleCols((prev) => ({ ...prev, [key]: e.target.checked }))}
                    />
                    <span className="nanu-cap">{key}</span>
                  </label>
                ))}
              </div>
            )}
          </div>

          {isAuthorized && (
            <>
              <Button variant="secondary" size="sm" disabled={exporting} onClick={() => handleExport("csv")} icon={<Download size={15} />}>
                CSV
              </Button>
              <Button variant="secondary" size="sm" disabled={exporting} onClick={() => handleExport("excel")} icon={<Download size={15} />}>
                Excel
              </Button>
              <Button variant="primary" size="sm" disabled={exporting} onClick={() => handleExport("pdf")} icon={<Download size={15} />}>
                PDF
              </Button>
            </>
          )}
        </div>
      </div>

      <RepairFilters
        filters={filters}
        onChange={updateFilters}
        onReset={() => setSearchParams(new URLSearchParams())}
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
              title="No matching repair records"
              description="Try clearing a filter or searching by a different phone number, IMEI, or repair reference."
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
                {r.brand_name} {r.model_name} • {formatDate(r.received_at)}
              </div>
              <div className="nanu-mobile-repair-card__foot tabular-nums">
                <StatusBadge type="payment" value={r.payment_status} />
                <span>Due: <strong>{formatCurrency(r.balance_due)}</strong></span>
              </div>
              <div className="nanu-mobile-repair-card__actions" onClick={(e) => e.stopPropagation()}>
                <Button variant="secondary" size="sm" onClick={() => navigate(`/repairs/${r.id}`)} icon={<Eye size={14} />}>
                  View
                </Button>
                <Button
                  variant="primary"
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
    </div>
  );
}
