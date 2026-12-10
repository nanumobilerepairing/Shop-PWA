import { Input } from "../../common/Input/Input";
import "./DateRangeFilter.css";

export function DateRangeFilter({ startDate, endDate, onStartDateChange, onEndDateChange }) {
  return (
    <div className="nanu-date-range">
      <Input
        label="From Date"
        type="date"
        value={startDate}
        onChange={(e) => onStartDateChange(e.target.value)}
      />
      <Input
        label="To Date"
        type="date"
        value={endDate}
        onChange={(e) => onEndDateChange(e.target.value)}
      />
    </div>
  );
}
