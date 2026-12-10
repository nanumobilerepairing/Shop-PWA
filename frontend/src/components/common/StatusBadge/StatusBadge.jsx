import { PAYMENT_STATUS_META, REPAIR_STATUS_META } from "../../../utils/constants";
import "./StatusBadge.css";

export function StatusBadge({ type = "repair", value, customLabel, customTone }) {
  const meta =
    type === "payment"
      ? PAYMENT_STATUS_META[value]
      : type === "repair"
      ? REPAIR_STATUS_META[value]
      : null;

  const label = customLabel || meta?.label || value || "Unknown";
  const tone = customTone || meta?.tone || "neutral";

  return (
    <span className={`nanu-badge nanu-badge--${tone}`}>
      <span className="nanu-badge__dot" aria-hidden="true" />
      <span>{label}</span>
    </span>
  );
}
