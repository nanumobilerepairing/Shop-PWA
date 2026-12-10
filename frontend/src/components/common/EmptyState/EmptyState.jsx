import { MascotIllustration } from "../../mascot/MascotIllustration/MascotIllustration";
import "./EmptyState.css";

export function EmptyState({
  title = "No records found",
  description = "Try adjusting your search or create a new entry.",
  pose = "standing",
  action = null,
}) {
  return (
    <div className="nanu-empty card">
      <div className="nanu-empty__visual">
        <MascotIllustration pose={pose} size="sm" alt={title} />
      </div>
      <h3 className="nanu-empty__title">{title}</h3>
      <p className="nanu-empty__desc">{description}</p>
      {action && <div className="nanu-empty__action">{action}</div>}
    </div>
  );
}
