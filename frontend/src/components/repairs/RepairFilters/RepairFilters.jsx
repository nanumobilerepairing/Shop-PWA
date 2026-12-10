import { useMemo } from "react";
import { X } from "lucide-react";
import { useBrands } from "../../../hooks/useBrands";
import { PAYMENT_STATUS_META, REPAIR_STATUS_META } from "../../../utils/constants";
import { SearchBar } from "../../common/SearchBar/SearchBar";
import { SearchableSelect } from "../../common/SearchableSelect/SearchableSelect";
import { Button } from "../../common/Button/Button";
import "./RepairFilters.css";

const SORT_OPTIONS = [
  { value: "newest", label: "Sort: Newest First" },
  { value: "oldest", label: "Sort: Oldest First" },
  { value: "customer_asc", label: "Sort: Customer (A–Z)" },
  { value: "customer_desc", label: "Sort: Customer (Z–A)" },
  { value: "brand_model", label: "Sort: Brand & Model" },
  { value: "amount_desc", label: "Sort: Highest Amount" },
  { value: "amount_asc", label: "Sort: Lowest Amount" },
  { value: "balance_desc", label: "Sort: Highest Balance Due" },
  { value: "updated_at", label: "Sort: Recently Updated" },
];

export function RepairFilters({
  filters,
  onChange,
  onReset,
  showStatusFilter = true,
}) {
  const { data: brands = [] } = useBrands();

  const repairStatusOptions = useMemo(
    () => [
      { value: "", label: "All Repair Statuses" },
      ...Object.entries(REPAIR_STATUS_META).map(([key, meta]) => ({
        value: key,
        label: meta.label,
      })),
    ],
    []
  );

  const paymentStatusOptions = useMemo(
    () => [
      { value: "", label: "All Payment Statuses" },
      ...Object.entries(PAYMENT_STATUS_META).map(([key, meta]) => ({
        value: key,
        label: meta.label,
      })),
    ],
    []
  );

  const brandOptions = useMemo(
    () => [
      { value: "", label: "All Brands" },
      ...brands.map((b) => ({
        value: String(b.id),
        label: b.brand_name,
      })),
    ],
    [brands]
  );

  const activeCount = [
    filters.status,
    filters.payment_status,
    filters.brand_id,
    filters.received_from,
    filters.received_to,
  ].filter(Boolean).length;

  return (
    <div className="nanu-filters card card-compact">
      <div className="nanu-filters__top">
        <SearchBar
          value={filters.search}
          onChange={(val) => onChange({ search: val, page: 1 })}
          placeholder="Search ref (NMR-...), customer, mobile, brand, model, IMEI..."
          ariaLabel="Search repair records"
        />

        <div className="nanu-filters__sort">
          <SearchableSelect
            ariaLabel="Sort repairs"
            placeholder="Sort repairs..."
            searchPlaceholder="Search sort option..."
            options={SORT_OPTIONS}
            value={filters.sort_by}
            onChange={(val) => onChange({ sort_by: val || "newest", page: 1 })}
            allowClear={false}
          />
        </div>

        {activeCount > 0 && (
          <Button variant="ghost" size="sm" onClick={onReset} icon={<X size={15} />}>
            Clear Filters ({activeCount})
          </Button>
        )}
      </div>

      <div className="nanu-filters__grid">
        {showStatusFilter && (
          <SearchableSelect
            ariaLabel="Filter by repair status"
            placeholder="All Repair Statuses"
            searchPlaceholder="Search status..."
            options={repairStatusOptions}
            value={filters.status}
            onChange={(val) => onChange({ status: val, page: 1 })}
            allowClear={false}
          />
        )}

        <SearchableSelect
          ariaLabel="Filter by payment status"
          placeholder="All Payment Statuses"
          searchPlaceholder="Search payment status..."
          options={paymentStatusOptions}
          value={filters.payment_status}
          onChange={(val) => onChange({ payment_status: val, page: 1 })}
          allowClear={false}
        />

        <SearchableSelect
          ariaLabel="Filter by mobile brand"
          placeholder="All Brands"
          searchPlaceholder="Search brand..."
          options={brandOptions}
          value={filters.brand_id ? String(filters.brand_id) : ""}
          onChange={(val) => onChange({ brand_id: val, page: 1 })}
          allowClear={false}
        />

        <label className="nanu-date-field" title="From date (Received)">
          <span className="nanu-date-field__tag">From</span>
          <span className="nanu-date-field__control">
            <input
              type="date"
              className="nanu-date-field__input"
              aria-label="Received from date"
              value={filters.received_from}
              onChange={(e) => onChange({ received_from: e.target.value, page: 1 })}
            />
            {!filters.received_from && (
              <span className="nanu-date-field__mobile-hint" aria-hidden="true">
                Select date
              </span>
            )}
          </span>
        </label>

        <label className="nanu-date-field" title="To date (Received)">
          <span className="nanu-date-field__tag">To</span>
          <span className="nanu-date-field__control">
            <input
              type="date"
              className="nanu-date-field__input"
              aria-label="Received to date"
              value={filters.received_to}
              onChange={(e) => onChange({ received_to: e.target.value, page: 1 })}
            />
            {!filters.received_to && (
              <span className="nanu-date-field__mobile-hint" aria-hidden="true">
                Select date
              </span>
            )}
          </span>
        </label>
      </div>

      {activeCount > 0 && (
        <div className="nanu-filters__indicator">
          <Filter size={13} />
          <span>{activeCount} active filter(s) applied</span>
        </div>
      )}
    </div>
  );
}
