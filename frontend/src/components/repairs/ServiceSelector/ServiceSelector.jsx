import { useMemo, useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { useServiceCategories } from "../../../hooks/useRepairs";
import { formatCurrency } from "../../../utils/formatCurrency";
import { Button } from "../../common/Button/Button";
import { Input } from "../../common/Input/Input";
import { SearchableSelect } from "../../common/SearchableSelect/SearchableSelect";
import { AddServiceModal } from "../AddServiceModal/AddServiceModal";
import "./ServiceSelector.css";

export function ServiceSelector({ services = [], onChange, error }) {
  const { data: categories = [], isLoading } = useServiceCategories(true);
  const [addModalOpen, setAddModalOpen] = useState(false);
  const [prefillServiceName, setPrefillServiceName] = useState("");
  const [activeLineIndex, setActiveLineIndex] = useState(0);
  const [extraCreatedCategories, setExtraCreatedCategories] = useState([]);

  const mergedCategories = useMemo(() => {
    const missingExtras = extraCreatedCategories.filter(
      (extra) => !categories.some((c) => String(c.id) === String(extra.id))
    );
    return [...categories, ...missingExtras];
  }, [categories, extraCreatedCategories]);

  const categoryOptions = useMemo(
    () =>
      mergedCategories.map((cat) => ({
        value: String(cat.id),
        label: cat.service_name,
        sublabel: cat.default_price ? `Suggested: ${formatCurrency(cat.default_price)}` : undefined,
      })),
    [mergedCategories]
  );

  const handleAddLine = () => {
    onChange([
      ...services,
      {
        category_id: "",
        description: "",
        quantity: 1,
        unit_price: "0",
      },
    ]);
  };

  const handleUpdateLine = (index, field, value, customCategories = mergedCategories) => {
    const updated = services.map((line, i) => {
      if (i !== index) return line;
      const next = { ...line, [field]: value };
      if (field === "category_id") {
        const cat = customCategories.find((c) => String(c.id) === String(value));
        if (cat?.default_price && (!line.unit_price || line.unit_price === "0")) {
          next.unit_price = String(cat.default_price);
        }
      }
      return next;
    });
    onChange(updated);
  };

  const handleRemoveLine = (index) => {
    if (services.length <= 1) return;
    onChange(services.filter((_, i) => i !== index));
  };

  const totalServicesAmount = services.reduce(
    (sum, s) => sum + Number(s.quantity || 1) * Number(s.unit_price || 0),
    0
  );

  return (
    <div className="nanu-service-selector">
      <div className="nanu-service-selector__head">
        <span className="field-label">
          Repair Services <span className="field-required">*</span>
        </span>
        <Button type="button" variant="secondary" size="sm" onClick={handleAddLine} icon={<Plus size={15} />}>
          Add Another Service
        </Button>
      </div>

      <div className="nanu-service-lines">
        {services.map((line, idx) => (
          <div key={idx} className="nanu-service-line">
            <div className="nanu-service-line__cat">
              <SearchableSelect
                label="Category"
                placeholder="Select service..."
                searchPlaceholder="Search repair service..."
                options={categoryOptions}
                value={line.category_id ? String(line.category_id) : ""}
                onChange={(val) => handleUpdateLine(idx, "category_id", val)}
                loading={isLoading}
                emptyText="Service not listed. Add it below."
                onAddMissing={(queryText) => {
                  setActiveLineIndex(idx);
                  setPrefillServiceName(queryText);
                  setAddModalOpen(true);
                }}
                addMissingLabel="Add Missing Service"
              />
            </div>

            <Input
              label="Details (Optional)"
              value={line.description}
              onChange={(e) => handleUpdateLine(idx, "description", e.target.value)}
              placeholder="e.g. Original OLED screen"
            />

            <Input
              label="Qty"
              type="number"
              min="1"
              max="100"
              value={line.quantity}
              onChange={(e) => handleUpdateLine(idx, "quantity", e.target.value)}
            />

            <Input
              label="Price (₹)"
              type="number"
              min="0"
              step="0.01"
              value={line.unit_price}
              onChange={(e) => handleUpdateLine(idx, "unit_price", e.target.value)}
            />

            <div className="nanu-service-line__remove">
              <button
                type="button"
                className="nanu-remove-line-btn"
                onClick={() => handleRemoveLine(idx)}
                disabled={services.length <= 1}
                title="Remove service line"
                aria-label="Remove service line"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}

      <div className="nanu-service-selector__total tabular-nums">
        Services Subtotal: <strong>{formatCurrency(totalServicesAmount)}</strong>
      </div>

      <AddServiceModal
        open={addModalOpen}
        onClose={() => setAddModalOpen(false)}
        initialServiceName={prefillServiceName}
        onServiceCreated={(created) => {
          const nextCategories = [...mergedCategories, created];
          setExtraCreatedCategories((prev) => [...prev, created]);
          handleUpdateLine(activeLineIndex, "category_id", String(created.id), nextCategories);
        }}
      />
    </div>
  );
}
