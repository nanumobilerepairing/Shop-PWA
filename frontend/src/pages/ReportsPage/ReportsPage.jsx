import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import toast from "react-hot-toast";
import { reportService } from "../../services/reportService";
import { extractErrorMessage } from "../../services/apiClient";
import { downloadFile } from "../../utils/downloadFile";
import { formatCurrency } from "../../utils/formatCurrency";
import { DateRangeFilter } from "../../components/reports/DateRangeFilter/DateRangeFilter";
import { ExportMenu } from "../../components/reports/ExportMenu/ExportMenu";
import { SearchableSelect } from "../../components/common/SearchableSelect/SearchableSelect";
import { StatCard } from "../../components/dashboard/StatCard/StatCard";
import { CheckCircle2, Clock, IndianRupee, Wrench } from "lucide-react";
import "./ReportsPage.css";

export function ReportsPage() {
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [granularity, setGranularity] = useState("daily");
  const [exporting, setExporting] = useState(false);

  const { data: collections } = useQuery({
    queryKey: ["reportCollections", { startDate, endDate, granularity }],
    queryFn: () =>
      reportService.getCollections({
        start_date: startDate || undefined,
        end_date: endDate || undefined,
        granularity,
      }),
  });

  const { data: repairsReport } = useQuery({
    queryKey: ["reportRepairs", { startDate, endDate }],
    queryFn: () =>
      reportService.getRepairs({
        start_date: startDate || undefined,
        end_date: endDate || undefined,
      }),
  });

  const { data: brandAnalytics = [] } = useQuery({
    queryKey: ["reportBrands"],
    queryFn: () => reportService.getBrands(),
  });

  const { data: serviceAnalytics = [] } = useQuery({
    queryKey: ["reportServices"],
    queryFn: () => reportService.getServices(),
  });

  const handleExport = async (format) => {
    setExporting(true);
    try {
      const response = await reportService.exportReport({
        format,
        received_from: startDate ? `${startDate}T00:00:00+05:30` : undefined,
        received_to: endDate ? `${endDate}T23:59:59+05:30` : undefined,
      });
      const ext = format === "excel" ? "xlsx" : format;
      downloadFile(response.data, `nanu-business-report.${ext}`);
      toast.success(`Downloaded ${format.toUpperCase()} report.`);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to export report."));
    } finally {
      setExporting(false);
    }
  };

  const chartSeries = (collections?.breakdown || []).map((row) => ({
    period: row.period,
    net: Number(row.net_collections || 0),
  }));

  const brandSeries = brandAnalytics.slice(0, 8).map((b) => ({
    name: b.brand_name,
    repairs: b.repair_count,
  }));

  return (
    <div className="nanu-reports-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Reports &amp; Business Analytics</h1>
          <p className="page-subtitle">
            Collections represent money received (not profit unless shop expenses are recorded separately).
          </p>
        </div>
        <ExportMenu onExport={handleExport} loading={exporting} />
      </div>

      <div className="card card-compact nanu-reports-controls">
        <DateRangeFilter
          startDate={startDate}
          endDate={endDate}
          onStartDateChange={setStartDate}
          onEndDateChange={setEndDate}
        />
        <div className="nanu-reports-granularity">
          <SearchableSelect
            label="Collection View"
            placeholder="Select view..."
            searchPlaceholder="Search view..."
            options={[
              { value: "daily", label: "Daily" },
              { value: "monthly", label: "Monthly" },
              { value: "yearly", label: "Yearly" },
            ]}
            value={granularity}
            onChange={(val) => setGranularity(val || "daily")}
            allowClear={false}
          />
        </div>
      </div>

      <div className="grid-4">
        <StatCard
          title="Net Collections"
          value={formatCurrency(collections?.net_collections)}
          icon={IndianRupee}
          tone="success"
          hint={`Receipts: ${formatCurrency(collections?.total_receipts)}`}
        />
        <StatCard
          title="Total Repairs"
          value={repairsReport?.total_received ?? 0}
          icon={Wrench}
          tone="primary"
          hint={`Outstanding: ${formatCurrency(collections?.total_outstanding_balance)}`}
        />
        <StatCard
          title="In Progress"
          value={repairsReport?.active_count ?? 0}
          icon={Clock}
          tone="purple"
        />
        <StatCard
          title="Completed Repairs"
          value={repairsReport?.completed_count ?? 0}
          icon={CheckCircle2}
          tone="teal"
          hint={
            repairsReport?.average_completion_hours != null
              ? `Avg completion: ${repairsReport.average_completion_hours} hrs`
              : undefined
          }
        />
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 className="section-heading">Collections Breakdown</h3>
          <div style={{ width: "100%", height: 250, marginTop: 14 }}>
            {chartSeries.length === 0 ? (
              <div className="nanu-chart-card__empty">No collection data for the selected period.</div>
            ) : (
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={chartSeries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" vertical={false} />
                  <XAxis dataKey="period" tick={{ fontSize: 12, fill: "var(--color-muted)" }} />
                  <YAxis tick={{ fontSize: 12, fill: "var(--color-muted)" }} />
                  <Tooltip formatter={(val) => [formatCurrency(val), "Net Collections"]} />
                  <Bar dataKey="net" fill="#F5B82E" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        <div className="card">
          <h3 className="section-heading">Frequently Repaired Brands</h3>
          <div style={{ width: "100%", height: 250, marginTop: 14 }}>
            {brandSeries.length === 0 ? (
              <div className="nanu-chart-card__empty">No brand data yet.</div>
            ) : (
              <ResponsiveContainer width="100%" height={240}>
                <BarChart data={brandSeries} layout="vertical" margin={{ left: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" horizontal={false} />
                  <XAxis type="number" tick={{ fontSize: 12, fill: "var(--color-muted)" }} />
                  <YAxis type="category" dataKey="name" tick={{ fontSize: 12, fill: "var(--color-text)" }} width={80} />
                  <Tooltip />
                  <Bar dataKey="repairs" fill="#0D0D0D" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      <div className="card">
        <h3 className="section-heading">Service Category Performance</h3>
        {serviceAnalytics.length === 0 ? (
          <p className="field-hint" style={{ marginTop: 10 }}>No service records yet.</p>
        ) : (
          <div className="nanu-service-analytics-list">
            {serviceAnalytics.map((s) => (
              <div key={s.category_id} className="nanu-service-analytics-row tabular-nums">
                <div>
                  <strong>{s.service_name}</strong>
                  <div className="nanu-cell-sub">{s.request_count} request(s)</div>
                </div>
                <strong>{formatCurrency(s.total_billed)}</strong>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
