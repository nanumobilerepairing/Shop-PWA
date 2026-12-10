import { Link } from "react-router-dom";
import {
  CheckCircle2,
  IndianRupee,
  Plus,
  Smartphone,
  Users,
  Wallet,
  Wrench,
} from "lucide-react";
import { useAuth } from "../../hooks/useAuth";
import { useCustomers } from "../../hooks/useCustomers";
import { useDashboardActivity, useDashboardCharts, useDashboardSummary } from "../../hooks/useDashboard";
import { formatCurrency } from "../../utils/formatCurrency";
import { Button } from "../../components/common/Button/Button";
import { Skeleton } from "../../components/common/Skeleton/Skeleton";
import { MascotIllustration } from "../../components/mascot/MascotIllustration/MascotIllustration";
import { StatCard } from "../../components/dashboard/StatCard/StatCard";
import { RevenueChart } from "../../components/dashboard/RevenueChart/RevenueChart";
import { RepairStatusChart } from "../../components/dashboard/RepairStatusChart/RepairStatusChart";
import { RecentActivity } from "../../components/dashboard/RecentActivity/RecentActivity";
import "./DashboardPage.css";

export function DashboardPage() {
  const { role } = useAuth();
  const isAuthorized = role === "owner" || role === "employee";

  const { data: summary, isLoading: summaryLoading, error: summaryError } = useDashboardSummary();
  const { data: activity } = useDashboardActivity(6);
  const { data: charts } = useDashboardCharts(14);
  const { data: customersMeta } = useCustomers({ page: 1, page_size: 1 });

  return (
    <div className="nanu-dashboard-page">
      <div className="nanu-dashboard-banner card">
        <div className="nanu-dashboard-banner__text">
          <span className="nanu-dashboard-banner__eyebrow">Workshop Overview</span>
          <h1 className="page-title">Welcome back, Arpit Ji</h1>
          <p className="page-subtitle">
            Track today&apos;s intake, repairs in progress, completed jobs, and payment collections at a glance.
          </p>
          <div className="nanu-dashboard-banner__cta">
            <Link to="/repairs/new">
              <Button variant="primary" size="lg" icon={<Plus size={18} />}>
                Add New Repair
              </Button>
            </Link>
            <Link to="/repairs/active">
              <Button variant="secondary" size="lg">
                View Active Services
              </Button>
            </Link>
          </div>
        </div>
        <div className="nanu-dashboard-banner__mascot">
          <MascotIllustration pose="default" size="sm" alt="Owner thumbs up" />
        </div>
      </div>

      {summaryError ? (
        <div className="card nanu-dash-error">Unable to load dashboard statistics. Please refresh.</div>
      ) : summaryLoading ? (
        <div className="grid-4">
          {Array.from({ length: 8 }).map((_, idx) => (
            <Skeleton key={idx} height={106} radius="var(--radius-lg)" />
          ))}
        </div>
      ) : (
        <div className="grid-4">
          <StatCard title="Today's New Repairs" value={summary?.today_new_repairs ?? 0} icon={Smartphone} tone="info" />
          <StatCard title="In Progress Repairs" value={summary?.in_progress_repairs ?? summary?.total_active_repairs ?? 0} icon={Wrench} tone="purple" />
          <StatCard title="Completed Repairs" value={summary?.completed_repairs ?? 0} icon={CheckCircle2} tone="success" />
          <StatCard title="Total Customers" value={customersMeta?.total ?? 0} icon={Users} tone="info" />
          {isAuthorized && (
            <>
              <StatCard
                title="Today's Collections"
                value={formatCurrency(summary?.today_collections)}
                icon={IndianRupee}
                tone="success"
              />
              <StatCard
                title="Outstanding Balance"
                value={formatCurrency(summary?.total_outstanding_balance)}
                icon={Wallet}
                tone="danger"
              />
            </>
          )}
        </div>
      )}

      {isAuthorized && (
        <div className="nanu-dash-meta-row">
          <span className="nanu-dash-chip">
            <Users size={15} /> Total Customers: <strong className="tabular-nums">{customersMeta?.total ?? 0}</strong>
          </span>
          {(charts?.top_brands || []).slice(0, 4).map((b) => (
            <span key={b.brand_name} className="nanu-dash-chip">
              {b.brand_name}: <strong className="tabular-nums">{b.count}</strong>
            </span>
          ))}
        </div>
      )}

      <div className="nanu-dash-charts">
        {isAuthorized && <RevenueChart data={charts?.collection_trend || []} />}
        <RepairStatusChart data={charts?.status_distribution || []} />
      </div>

      <RecentActivity
        repairs={activity?.recent_repairs || []}
        payments={activity?.recent_payments || []}
        showPayments={isAuthorized}
      />
    </div>
  );
}
