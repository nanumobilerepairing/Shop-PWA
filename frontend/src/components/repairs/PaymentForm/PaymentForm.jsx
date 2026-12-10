import { Banknote, Smartphone } from "lucide-react";
import { PAYMENT_METHODS } from "../../../utils/constants";
import { Input } from "../../common/Input/Input";
import "./PaymentForm.css";

export function PaymentForm({
  values,
  onChangeField,
  isInlineAdvance = false,
  isRefund = false,
  errors = {},
}) {
  return (
    <div className="nanu-payment-form">
      <div className="grid-2">
        <Input
          label={isInlineAdvance ? "Paid Amount (₹)" : "Amount (₹)"}
          type="number"
          min="0"
          step="0.01"
          required={!isInlineAdvance}
          value={values.amount}
          onChange={(e) => onChangeField("amount", e.target.value)}
          placeholder="0.00"
          error={errors.amount}
        />

        <div className="nanu-field">
          <label className="field-label">Payment Method</label>
          <div className="nanu-pay-method-pills" role="radiogroup" aria-label="Payment method">
            {PAYMENT_METHODS.map((m) => {
              const active = values.payment_method === m.value;
              const Icon = m.value === "upi" ? Smartphone : Banknote;
              return (
                <button
                  key={m.value}
                  type="button"
                  role="radio"
                  aria-checked={active}
                  className={`nanu-pay-pill ${active ? "is-active" : ""}`}
                  onClick={() => onChangeField("payment_method", m.value)}
                >
                  <Icon size={16} />
                  <span>{m.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {isRefund && (
        <Input
          label="Refund Reason"
          required
          value={values.notes}
          onChange={(e) => onChangeField("notes", e.target.value)}
          placeholder="Enter brief reason for refund"
          error={errors.notes}
        />
      )}
    </div>
  );
}
