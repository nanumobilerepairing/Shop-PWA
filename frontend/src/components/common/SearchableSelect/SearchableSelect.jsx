import { useEffect, useId, useMemo, useRef, useState } from "react";
import { Check, ChevronDown, Plus, Search, X } from "lucide-react";
import "./SearchableSelect.css";

export function SearchableSelect({
  label,
  ariaLabel,
  required = false,
  placeholder = "Select an option...",
  searchPlaceholder = "Type to search...",
  options = [],
  value = "",
  onChange,
  onSearchChange,
  loading = false,
  disabled = false,
  error,
  emptyText = "No matching items found",
  onAddMissing,
  addMissingLabel = "Add missing item",
  allowClear = true,
  searchable = true,
}) {
  const id = useId();
  const containerRef = useRef(null);
  const searchInputRef = useRef(null);
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [activeIndex, setActiveIndex] = useState(0);

  const selectedOption = useMemo(
    () => options.find((opt) => String(opt.value) === String(value)) || null,
    [options, value]
  );

  const filteredOptions = useMemo(() => {
    if (onSearchChange) return options; // server-side filtered
    const q = query.trim().toLowerCase();
    if (!q) return options;
    return options.filter(
      (opt) =>
        opt.label.toLowerCase().includes(q) ||
        (opt.sublabel && opt.sublabel.toLowerCase().includes(q))
    );
  }, [options, query, onSearchChange]);

  useEffect(() => {
    const handleOutside = (e) => {
      if (containerRef.current && !containerRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handleOutside);
    return () => document.removeEventListener("mousedown", handleOutside);
  }, []);

  useEffect(() => {
    if (open) {
      setActiveIndex(0);
      setTimeout(() => searchInputRef.current?.focus(), 20);
    } else {
      setQuery("");
      if (onSearchChange) onSearchChange("");
    }
  }, [open, onSearchChange]);

  const handleQueryInput = (val) => {
    setQuery(val);
    setActiveIndex(0);
    if (onSearchChange) onSearchChange(val);
  };

  const handleSelect = (opt) => {
    onChange(opt.value, opt);
    setOpen(false);
  };

  const handleKeyDown = (e) => {
    if (!open) {
      if (e.key === "Enter" || e.key === " " || e.key === "ArrowDown") {
        e.preventDefault();
        if (!disabled) setOpen(true);
      }
      return;
    }
    if (e.key === "Escape") {
      setOpen(false);
    } else if (e.key === "ArrowDown") {
      e.preventDefault();
      setActiveIndex((prev) => Math.min(prev + 1, Math.max(0, filteredOptions.length - 1)));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActiveIndex((prev) => Math.max(prev - 1, 0));
    } else if (e.key === "Enter" && filteredOptions[activeIndex]) {
      e.preventDefault();
      handleSelect(filteredOptions[activeIndex]);
    }
  };

  return (
    <div className="nanu-select-wrap" ref={containerRef}>
      {label && (
        <label htmlFor={id} className="field-label">
          <span>{label}</span>
          {required && <span className="field-required">*</span>}
        </label>
      )}

      <div
        id={id}
        role="combobox"
        aria-label={ariaLabel || label || placeholder}
        aria-expanded={open}
        aria-haspopup="listbox"
        tabIndex={disabled ? -1 : 0}
        onKeyDown={handleKeyDown}
        onClick={() => !disabled && setOpen((o) => !o)}
        className={`nanu-select-trigger ${open ? "is-open" : ""} ${disabled ? "is-disabled" : ""} ${error ? "is-error" : ""}`}
      >
        <span className={`nanu-select-value ${!selectedOption ? "is-placeholder" : ""}`}>
          {selectedOption ? selectedOption.label : placeholder}
        </span>
        <span className="nanu-select-actions">
          {allowClear && selectedOption && !disabled && (
            <button
              type="button"
              className="nanu-select-clear"
              aria-label="Clear selection"
              onClick={(e) => {
                e.stopPropagation();
                onChange("", null);
              }}
            >
              <X size={14} />
            </button>
          )}
          <ChevronDown size={17} className={`nanu-select-chevron ${open ? "is-rotated" : ""}`} />
        </span>
      </div>

      {open && (
        <div className="nanu-select-popover" role="listbox">
          {searchable && (
            <div className="nanu-select-search">
              <Search size={15} className="nanu-select-search-icon" />
              <input
                ref={searchInputRef}
                type="text"
                value={query}
                onChange={(e) => handleQueryInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={searchPlaceholder}
                className="nanu-select-search-input"
              />
            </div>
          )}

          <div className="nanu-select-list">
            {loading ? (
              <div className="nanu-select-status">Loading options...</div>
            ) : filteredOptions.length === 0 ? (
              <div className="nanu-select-status">{emptyText}</div>
            ) : (
              filteredOptions.map((opt, idx) => {
                const isSelected = String(opt.value) === String(value);
                const isActive = idx === activeIndex;
                return (
                  <button
                    key={opt.value}
                    type="button"
                    role="option"
                    aria-selected={isSelected}
                    className={`nanu-select-option ${isSelected ? "is-selected" : ""} ${isActive ? "is-active" : ""}`}
                    onMouseEnter={() => setActiveIndex(idx)}
                    onClick={() => handleSelect(opt)}
                  >
                    <div className="nanu-select-option-text">
                      <span className="nanu-select-option-label">{opt.label}</span>
                      {opt.sublabel && <span className="nanu-select-option-sub">{opt.sublabel}</span>}
                    </div>
                    {isSelected && <Check size={16} className="nanu-select-check" />}
                  </button>
                );
              })
            )}
          </div>

          {onAddMissing && (
            <button
              type="button"
              className="nanu-select-add"
              onClick={() => {
                setOpen(false);
                onAddMissing(query.trim());
              }}
            >
              <Plus size={15} />
              <span>{addMissingLabel}</span>
            </button>
          )}
        </div>
      )}

      {error && (
        <p className="field-error" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}
