import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { reportService } from "../../services/reportService";
import { extractErrorMessage } from "../../services/apiClient";
import { formatDate } from "../../utils/formatDate";
import { DataTable } from "../../components/common/DataTable/DataTable";
import { Pagination } from "../../components/common/Pagination/Pagination";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { DateRangeFilter } from "../../components/reports/DateRangeFilter/DateRangeFilter";
import { SearchableSelect } from "../../components/common/SearchableSelect/SearchableSelect";
import "./AuditLogsPage.css";

export function AuditLogsPage() {
  const [entityType, setEntityType] = useState("");
  const [action, setAction] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [page, setPage] = useState(1);

  const { data, isLoading, error } = useQuery({
    queryKey: ["auditLogs", { entityType, action, dateFrom, dateTo, page }],
    queryFn: () =>
      reportService.listAuditLogs({
        entity_type: entityType || undefined,
        action: action || undefined,
        date_from: dateFrom ? `${dateFrom}T00:00:00+05:30` : undefined,
        date_to: dateTo ? `${dateTo}T23:59:59+05:30` : undefined,
        page,
        page_size: 20,
      }),
  });

  const logs = data?.items || [];
  const total = data?.total || 0;

  const columns = [
    {
      header: "Timestamp",
      cell: ({ row }) => formatDate(row.original.created_at, { includeTime: true }),
    },
    {
      header: "Entity",
      cell: ({ row }) => (
        <div>
          <strong className="nanu-cap">{row.original.entity_type.replace("_", " ")}</strong>
          <div className="nanu-cell-sub">{row.original.entity_id}</div>
        </div>
      ),
    },
    {
      header: "Action",
      cell: ({ row }) => <span className="nanu-audit-action">{row.original.action}</span>,
    },
    {
      header: "Updated Details",
      cell: ({ row }) => (
        <code className="nanu-audit-json">
          {row.original.new_values ? JSON.stringify(row.original.new_values).slice(0, 120) : "—"}
        </code>
      ),
    },
  ];

  return (
    <div className="nanu-audit-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Audit Logs</h1>
          <p className="page-subtitle">Owner-only trail of record creations, modifications, status transitions, refunds, and restores.</p>
        </div>
      </div>

      <div className="card card-compact nanu-payments-filters">
        <div className="nanu-payments-filters__selects">
          <SearchableSelect
            ariaLabel="Filter by entity type"
            placeholder="All Entities"
            searchPlaceholder="Search entity..."
            options={[
              { value: "", label: "All Entities" },
              { value: "repair_job", label: "Repair Jobs" },
              { value: "payment", label: "Payments" },
              { value: "customer", label: "Customers" },
              { value: "device", label: "Devices" },
              { value: "mobile_model", label: "Mobile Models" },
              { value: "backup", label: "Backups" },
              { value: "shop_settings", label: "Shop Settings" },
            ]}
            value={entityType}
            onChange={(val) => {
              setEntityType(val);
              setPage(1);
            }}
            allowClear={false}
          />

          <SearchableSelect
            ariaLabel="Filter by audit action"
            placeholder="All Actions"
            searchPlaceholder="Search action..."
            options={[
              { value: "", label: "All Actions" },
              { value: "create", label: "Create" },
              { value: "update", label: "Update" },
              { value: "status_change", label: "Status Change" },
              { value: "refund", label: "Refund" },
              { value: "delete", label: "Soft Delete" },
              { value: "restore", label: "Restore" },
            ]}
            value={action}
            onChange={(val) => {
              setAction(val);
              setPage(1);
            }}
            allowClear={false}
          />
        </div>

        <DateRangeFilter
          startDate={dateFrom}
          endDate={dateTo}
          onStartDateChange={(val) => {
            setDateFrom(val);
            setPage(1);
          }}
          onEndDateChange={(val) => {
            setDateTo(val);
            setPage(1);
          }}
        />
      </div>

      {error ? (
        <div className="card nanu-dash-error">{extractErrorMessage(error)}</div>
      ) : (
        <DataTable
          data={logs}
          columns={columns}
          loading={isLoading}
          emptyState={<EmptyState pose="standing" title="No audit events match your filters" description="System modifications appear here automatically." />}
          renderMobileCard={(log) => (
            <div className="card nanu-mobile-repair-card">
              <div className="nanu-mobile-repair-card__head">
                <strong className="nanu-cap">{log.entity_type}</strong>
                <span className="nanu-audit-action">{log.action}</span>
              </div>
              <div className="nanu-cell-sub">{formatDate(log.created_at, { includeTime: true })}</div>
              <code className="nanu-audit-json">
                {log.new_values ? JSON.stringify(log.new_values).slice(0, 120) : "—"}
              </code>
            </div>
          )}
        />
      )}

      <Pagination page={page} pageSize={20} total={total} onPageChange={setPage} />
    </div>
  );
}
