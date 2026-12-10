import { formatCurrency } from "../../../utils/formatCurrency";
import { calculateBalance } from "../../../utils/calculateBalance";
import { StatusBadge } from "../../common/StatusBadge/StatusBadge";
import { Button } from "../../common/Button/Button";
import "./RepairSummary.css";

export function RepairSummary({
  estimatedAmount,
  agreedAmount,
  discountAmount = 0,
  servicesSubtotal = 0,
  advanceAmount,
  customerName,
  deviceLabel,
  servicesCount = 0,
  submitting = false,
  onSubmit,
  disabled = false,
}) {
  const fin = calculateBalance({
    agreedAmount,
    estimatedAmount,
    advanceAmount,
  });
  const numericDiscount = Math.max(0, Number(discountAmount || 0));
  const displaySubtotal =
    Number(servicesSubtotal || 0) > 0
      ? Number(servicesSubtotal)
      : Math.round((fin.targetAmount + numericDiscount) * 100) / 100;

  return (
    <aside className="nanu-repair-summary card">
      <div className="nanu-repair-summary__head">
        <h3 className="section-heading">Live Payment Summary</h3>
        <StatusBadge type="payment" value={fin.paymentStatus} />
      </div>

      <div className="nanu-repair-summary__context">
        <div>
          <span className="nanu-summary-muted">Customer</span>
          <strong>{customerName || "Not entered yet"}</strong>
        </div>
        <div>
          <span className="nanu-summary-muted">Device</span>
          <strong>{deviceLabel || "Not selected yet"}</strong>
        </div>
        <div>
          <span className="nanu-summary-muted">Services</span>
          <strong>{servicesCount} item(s)</strong>
        </div>
      </div>

      <div className="nanu-repair-summary__rows tabular-nums">
        {numericDiscount > 0 ? (
          <>
            <div className="nanu-summary-row">
              <span>Total Amount</span>
              <strong>{formatCurrency(displaySubtotal)}</strong>
            </div>
            <div className="nanu-summary-row">
              <span>Discount</span>
              <strong className="is-success">− {formatCurrency(numericDiscount)}</strong>
            </div>
            <div className="nanu-summary-row">
              <span>Net Payable Amount</span>
              <strong>{formatCurrency(fin.targetAmount)}</strong>
            </div>
          </>
        ) : (
          <div className="nanu-summary-row">
            <span>Net Payable Amount</span>
            <strong>{formatCurrency(fin.targetAmount)}</strong>
          </div>
        )}
        <div className="nanu-summary-row">
          <span>Paid Amount</span>
          <strong className="is-success">{formatCurrency(fin.netPaid)}</strong>
        </div>
        <div className="nanu-summary-divider" />
        <div className="nanu-summary-row nanu-summary-row--balance">
          <span>{fin.balanceDue < 0 ? "Refund / Overpaid" : "Remaining Balance"}</span>
          <strong className={fin.balanceDue < 0 ? "is-purple" : fin.balanceDue > 0 ? "is-danger" : "is-success"}>
            {formatCurrency(Math.abs(fin.balanceDue))}
          </strong>
        </div>
      </div>

      <Button
        type="submit"
        variant="primary"
        size="lg"
        fullWidth
        loading={submitting}
        disabled={disabled}
        onClick={onSubmit}
      >
        Register Repair Job
      </Button>
    </aside>
  );
}
