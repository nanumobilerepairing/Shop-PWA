import { Link, useNavigate, useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Plus, Smartphone } from "lucide-react";
import { useCustomerDetail } from "../../hooks/useCustomers";
import { customerService } from "../../services/customerService";
import { extractErrorMessage } from "../../services/apiClient";
import { formatCurrency } from "../../utils/formatCurrency";
import { formatDate } from "../../utils/formatDate";
import { Button } from "../../components/common/Button/Button";
import { StatusBadge } from "../../components/common/StatusBadge/StatusBadge";
import { Skeleton } from "../../components/common/Skeleton/Skeleton";
import "./CustomerDetailsPage.css";

export function CustomerDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const { data: customer, isLoading, error } = useCustomerDetail(id);
  const { data: devices = [] } = useQuery({
    queryKey: ["customerDevices", id],
    queryFn: () => customerService.getDevices(id),
    enabled: Boolean(id),
  });
  const { data: repairs = [] } = useQuery({
    queryKey: ["customerRepairs", id],
    queryFn: () => customerService.getRepairs(id),
    enabled: Boolean(id),
  });

  if (isLoading) {
    return (
      <div className="nanu-details-loading">
        <Skeleton height={100} />
        <Skeleton height={220} />
      </div>
    );
  }

  if (error || !customer) {
    return (
      <div className="card">
        <p className="field-error">{extractErrorMessage(error, "Customer not found.")}</p>
      </div>
    );
  }

  return (
    <div className="nanu-customer-details">
      <div className="page-header">
        <div>
          <Link to="/customers" className="nanu-back-link">
            <ArrowLeft size={15} /> Back to Customers
          </Link>
          <h1 className="page-title">{customer.full_name}</h1>
          <p className="page-subtitle">
            {customer.phone}
            {customer.alternate_phone ? ` • Alt: ${customer.alternate_phone}` : ""}
            {customer.address ? ` • ${customer.address}` : ""}
          </p>
        </div>

        <Button
          variant="primary"
          onClick={() => navigate(`/repairs/new?customerId=${customer.id}`)}
          icon={<Plus size={16} />}
        >
          New Repair for Customer
        </Button>
      </div>

      <div className="grid-3">
        <div className="card">
          <span className="nanu-detail-label">Total Repairs</span>
          <strong className="nanu-customer-stat tabular-nums">{customer.repair_count}</strong>
        </div>
        <div className="card">
          <span className="nanu-detail-label">Registered Devices</span>
          <strong className="nanu-customer-stat tabular-nums">{devices.length}</strong>
        </div>
        <div className="card">
          <span className="nanu-detail-label">Outstanding Balance</span>
          <strong
            className={`nanu-customer-stat tabular-nums ${
              Number(customer.outstanding_balance) > 0 ? "is-danger" : "is-success"
            }`}
          >
            {formatCurrency(customer.outstanding_balance)}
          </strong>
        </div>
      </div>

      <div className="card nanu-detail-card">
        <h3 className="section-heading">Registered Devices</h3>
        {devices.length === 0 ? (
          <p className="field-hint">No devices registered yet.</p>
        ) : (
          <div className="nanu-customer-devices">
            {devices.map((d) => (
              <div key={d.id} className="nanu-customer-device-card">
                <Smartphone size={18} />
                <div>
                  <strong>{d.brand_name} {d.model_name}</strong>
                  <div className="nanu-cell-sub">
                    IMEI: {d.masked_imei_1 || "—"} {d.colour ? `• ${d.colour}` : ""}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="card nanu-detail-card">
        <h3 className="section-heading">Repair &amp; Payment History</h3>
        {repairs.length === 0 ? (
          <p className="field-hint">No repair history for this customer yet.</p>
        ) : (
          <div className="nanu-customer-repairs">
            {repairs.map((r) => (
              <Link key={r.id} to={`/repairs/${r.id}`} className="nanu-customer-repair-row">
                <div>
                  <strong>{r.repair_reference}</strong> — {r.brand_name} {r.model_name}
                  <div className="nanu-cell-sub">
                    {(r.services || []).map((s) => s.category_name).join(", ") || "Repair"} • {formatDate(r.received_at)}
                  </div>
                </div>
                <div className="nanu-customer-repair-row__right">
                  <StatusBadge type="repair" value={r.status} />
                  <StatusBadge type="payment" value={r.payment_status} />
                  <strong className="tabular-nums">{formatCurrency(r.balance_due)} due</strong>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
