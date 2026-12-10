import { CheckCircle2, Clock } from "lucide-react";
import { REPAIR_STATUS_META } from "../../../utils/constants";
import { formatDate } from "../../../utils/formatDate";
import "./RepairTimeline.css";

const MAIN_FLOW = ["in_progress", "completed"];

export function RepairTimeline({ currentStatus, history = [] }) {
  const normalizedStatus = currentStatus === "completed" ? "completed" : "in_progress";
  const currentIndex = MAIN_FLOW.indexOf(normalizedStatus);

  return (
    <div className="nanu-timeline-wrap">
      <div className="nanu-progress-steps" aria-label="Repair lifecycle stages">
        {MAIN_FLOW.map((step, idx) => {
          const meta = REPAIR_STATUS_META[step];
          const done = currentIndex >= idx;
          const active = normalizedStatus === step;

          return (
            <div key={step} className={`nanu-progress-step ${done ? "is-done" : ""} ${active ? "is-active" : ""}`}>
              <div className="nanu-progress-step__dot">
                {done ? <CheckCircle2 size={16} /> : <Clock size={14} />}
              </div>
              <span className="nanu-progress-step__label">{meta?.label || step}</span>
            </div>
          );
        })}
      </div>

      {history.length > 0 && (
        <div className="nanu-history-log">
          <h4 className="nanu-history-log__title">Status Audit Trail</h4>
          <ul className="nanu-history-list">
            {history.map((item) => (
              <li key={item.id} className="nanu-history-item">
                <div className="nanu-history-item__head">
                  <strong>{REPAIR_STATUS_META[item.new_status]?.label || item.new_status}</strong>
                  <span>{formatDate(item.changed_at, { includeTime: true })}</span>
                </div>
                {item.notes && <p className="nanu-history-item__notes">{item.notes}</p>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
