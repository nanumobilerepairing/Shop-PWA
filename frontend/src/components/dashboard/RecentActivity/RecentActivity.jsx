import { Link } from "react-router-dom";
import { ArrowRight, IndianRupee, Smartphone } from "lucide-react";
import { formatCurrency } from "../../../utils/formatCurrency";
import { formatDate } from "../../../utils/formatDate";
import { StatusBadge } from "../../common/StatusBadge/StatusBadge";
import "./RecentActivity.css";

export function RecentActivity({ repairs = [], payments = [], showPayments = true }) {
  return (
    <div className={`nanu-activity-grid ${!showPayments ? "is-single" : ""}`}>
      <div className="card nanu-activity-card">
        <div className="nanu-activity-card__header">
          <h3 className="section-heading">Recent Repair Jobs</h3>
          <Link to="/repairs/active" className="nanu-activity-link">
            View active <ArrowRight size={14} />
          </Link>
        </div>

        {repairs.length === 0 ? (
          <p className="nanu-activity-empty">No recent repair records.</p>
        ) : (
          <ul className="nanu-activity-list">
            {repairs.map((r) => (
              <li key={r.id}>
                <Link to={`/repairs/${r.id}`} className="nanu-activity-item">
                  <div className="nanu-activity-item__icon">
                    <Smartphone size={17} />
                  </div>
                  <div className="nanu-activity-item__body">
                    <div className="nanu-activity-item__title">
                      <span>{r.repair_reference}</span>
                      <span className="nanu-activity-item__sep">•</span>
                      <span>{r.customer_name}</span>
                    </div>
                    <div className="nanu-activity-item__sub">
                      {r.brand_name} {r.model_name} • {formatDate(r.received_at)}
                    </div>
                  </div>
                  <StatusBadge type="repair" value={r.status} />
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>

      {showPayments && (
        <div className="card nanu-activity-card">
          <div className="nanu-activity-card__header">
            <h3 className="section-heading">Recent Payments</h3>
            <Link to="/payments" className="nanu-activity-link">
              All payments <ArrowRight size={14} />
            </Link>
          </div>

          {payments.length === 0 ? (
            <p className="nanu-activity-empty">No recent payment transactions.</p>
          ) : (
            <ul className="nanu-activity-list">
              {payments.map((p) => (
                <li key={p.id}>
                  <Link to={`/repairs/${p.repair_id}`} className="nanu-activity-item">
                    <div className="nanu-activity-item__icon nanu-activity-item__icon--gold">
                      <IndianRupee size={17} />
                    </div>
                    <div className="nanu-activity-item__body">
                      <div className="nanu-activity-item__title">
                        <span>{p.customer_name || p.repair_reference}</span>
                      </div>
                      <div className="nanu-activity-item__sub">
                        {p.repair_reference} • {p.payment_method.toUpperCase()} • {formatDate(p.paid_at, { includeTime: true })}
                      </div>
                    </div>
                    <span
                      className={`nanu-activity-amount tabular-nums ${
                        p.transaction_type === "refund" ? "is-refund" : ""
                      }`}
                    >
                      {p.transaction_type === "refund" ? "−" : "+"}
                      {formatCurrency(p.amount)}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
