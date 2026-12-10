import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Calendar, IndianRupee, RotateCcw, Wallet } from "lucide-react";
import toast from "react-hot-toast";
import { usePayments, usePaymentSummary } from "../../hooks/usePayments";
import { reportService } from "../../services/reportService";
import { extractErrorMessage } from "../../services/apiClient";
import { PAYMENT_METHODS } from "../../utils/constants";
import { downloadFile } from "../../utils/downloadFile";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";
import { StatCard } from "../../components/dashboard/StatCard/StatCard";
import { DataTable } from "../../components/common/DataTable/DataTable";
import { Pagination } from "../../components/common/Pagination/Pagination";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { DateRangeFilter } from "../../components/reports/DateRangeFilter/DateRangeFilter";
import { ExportMenu } from "../../components/reports/ExportMenu/ExportMenu";
import { SearchableSelect } from "../../components/common/SearchableSelect/SearchableSelect";
import "./PaymentsPage.css";

export function PaymentsPage() {
  const navigate = useNavigate();
  const [method, setMethod] = useState("");
  const [txType, setTxType] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [page, setPage] = useState(1);
  const [exporting, setExporting] = useState(false);

  const { data: summary } = usePaymentSummary();
  const params = useMemo(
    () => ({
      payment_method: method || undefined,
      transaction_type: txType || undefined,
      paid_from: startDate ? `${startDate}T00:00:00+05:30` : undefined,
      paid_to: endDate ? `${endDate}T23:59:59+05:30` : undefined,
      page,
      page_size: 20,
    }),
    [method, txType, startDate, endDate, page]
  );

  const { data, isLoading, error } = usePayments(params);
  const payments = data?.items || [];
  const total = data?.total || 0;

  const handleExport = async (format) => {
    setExporting(true);
    try {
      const response = await reportService.exportReport({
        format,
        received_from: startDate ? `${startDate}T00:00:00+05:30` : undefined,
        received_to: endDate ? `${endDate}T23:59:59+05:30` : undefined,
      });
      const ext = format === "excel" ? "xlsx" : format;
      downloadFile(response.data, `nanu-financial-report.${ext}`);
      toast.success("Report downloaded.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to export financial report."));
    } finally {
      setExporting(false);
    }
  };

  const columns = [
    {
      header: "Date",
      cell: ({ row }) => formatDate(row.original.paid_at, { includeTime: true }),
    },
    {
      header: "Repair",
      cell: ({ row }) => (
        <div>
          <strong>{row.original.repair_reference || "—"}</strong>
          <div className="nanu-cell-sub">{row.original.customer_name || ""}</div>
        </div>
      ),
    },
    {
      header: "Type",
      cell: ({ row }) => (
        <span className={`nanu-tx-tag nanu-tx-tag--${row.original.transaction_type}`}>
          {row.original.transaction_type === "refund" ? "Refund" : "Receipt"}
        </span>
      ),
    },
    {
      header: "Method",
      cell: ({ row }) => <span className="nanu-cap">{row.original.payment_method.replace("_", " ")}</span>,
    },
    {
      header: "Amount",
      cell: ({ row }) => (
        <strong className={`tabular-nums ${row.original.transaction_type === "refund" ? "is-danger" : "is-success"}`}>
          {row.original.transaction_type === "refund" ? "−" : "+"}
          {formatCurrency(row.original.amount)}
        </strong>
      ),
    },
  ];

  return (
    <div className="nanu-payments-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Payments &amp; Collections</h1>
          <p className="page-subtitle">Money received, refunds, and outstanding repair balances across the ledger.</p>
        </div>
        <ExportMenu onExport={handleExport} loading={exporting} />
      </div>

      <div className="grid-4">
        <StatCard title="Today's Collections" value={formatCurrency(summary?.today_collections)} icon={IndianRupee} tone="success" />
        <StatCard title="Monthly Collections" value={formatCurrency(summary?.monthly_collections)} icon={Calendar} tone="primary" />
        <StatCard title="Yearly Collections" value={formatCurrency(summary?.yearly_collections)} icon={Wallet} tone="info" />
        <StatCard
          title="Outstanding Balances"
          value={formatCurrency(summary?.total_outstanding_balance)}
          icon={RotateCcw}
          tone="danger"
          hint={`Total Refunds: ${formatCurrency(summary?.total_refunds)}`}
        />
      </div>

      {summary?.method_breakdown && Object.keys(summary.method_breakdown).length > 0 && (
        <div className="card card-compact nanu-method-strip">
          <span className="nanu-method-strip__title">Method Breakdown:</span>
          {Object.entries(summary.method_breakdown).map(([m, amt]) => (
            <span key={m} className="nanu-dash-chip tabular-nums">
              <span className="nanu-cap">{m.replace("_", " ")}</span>: <strong>{formatCurrency(amt)}</strong>
            </span>
          ))}
        </div>
      )}

      <div className="card card-compact nanu-payments-filters">
        <div className="nanu-payments-filters__selects">
          <SearchableSelect
            ariaLabel="Filter by payment method"
            placeholder="All Payment Methods"
            searchPlaceholder="Search payment method..."
            options={[
              { value: "", label: "All Payment Methods" },
              ...PAYMENT_METHODS.map((m) => ({ value: m.value, label: m.label })),
            ]}
            value={method}
            onChange={(val) => {
              setMethod(val);
              setPage(1);
            }}
            allowClear={false}
          />

          <SearchableSelect
            ariaLabel="Filter by transaction type"
            placeholder="All Transactions"
            searchPlaceholder="Search transaction type..."
            options={[
              { value: "", label: "All Transactions" },
              { value: "receipt", label: "Receipts Only" },
              { value: "refund", label: "Refunds Only" },
            ]}
            value={txType}
            onChange={(val) => {
              setTxType(val);
              setPage(1);
            }}
            allowClear={false}
          />
        </div>

        <DateRangeFilter
          startDate={startDate}
          endDate={endDate}
          onStartDateChange={(val) => {
            setStartDate(val);
            setPage(1);
          }}
          onEndDateChange={(val) => {
            setEndDate(val);
            setPage(1);
          }}
        />
      </div>

      {error ? (
        <div className="card nanu-dash-error">{extractErrorMessage(error)}</div>
      ) : (
        <DataTable
          data={payments}
          columns={columns}
          loading={isLoading}
          onRowClick={(p) => navigate(`/repairs/${p.repair_id}`)}
          emptyState={
            <EmptyState
              pose="default"
              title="No payment transactions found"
              description="Recorded advance payments, partial settlements, and refunds appear here."
            />
          }
          renderMobileCard={(p) => (
            <div className="card nanu-mobile-repair-card" onClick={() => navigate(`/repairs/${p.repair_id}`)}>
              <div className="nanu-mobile-repair-card__head">
                <strong>{p.repair_reference || "Repair"}</strong>
                <strong className={`tabular-nums ${p.transaction_type === "refund" ? "is-danger" : "is-success"}`}>
                  {p.transaction_type === "refund" ? "−" : "+"}
                  {formatCurrency(p.amount)}
                </strong>
              </div>
              <div className="nanu-mobile-repair-card__sub">
                {p.customer_name} • {p.payment_method.toUpperCase()} • {formatDate(p.paid_at, { includeTime: true })}
              </div>
            </div>
          )}
        />
      )}

      <Pagination page={page} pageSize={20} total={total} onPageChange={setPage} />
    </div>
  );
}
