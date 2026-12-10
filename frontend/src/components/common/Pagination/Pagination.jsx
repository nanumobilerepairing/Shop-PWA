import { ChevronLeft, ChevronRight } from "lucide-react";
import { Button } from "../Button/Button";
import "./Pagination.css";

export function Pagination({ page = 1, pageSize = 20, total = 0, onPageChange }) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  if (total <= pageSize && page === 1) return null;

  const start = total === 0 ? 0 : (page - 1) * pageSize + 1;
  const end = Math.min(total, page * pageSize);

  return (
    <div className="nanu-pagination">
      <span className="nanu-pagination__info tabular-nums">
        Showing {start}–{end} of {total}
      </span>
      <div className="nanu-pagination__controls">
        <Button
          variant="secondary"
          size="sm"
          disabled={page <= 1}
          onClick={() => onPageChange(page - 1)}
          icon={<ChevronLeft size={16} />}
        >
          Prev
        </Button>
        <span className="nanu-pagination__page tabular-nums">
          Page {page} of {totalPages}
        </span>
        <Button
          variant="secondary"
          size="sm"
          disabled={page >= totalPages}
          onClick={() => onPageChange(page + 1)}
        >
          <span>Next</span>
          <ChevronRight size={16} />
        </Button>
      </div>
    </div>
  );
}
