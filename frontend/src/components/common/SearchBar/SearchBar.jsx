import { Search, X } from "lucide-react";
import "./SearchBar.css";

export function SearchBar({ value, onChange, placeholder = "Search...", ariaLabel = "Search" }) {
  return (
    <div className="nanu-searchbar">
      <Search size={17} className="nanu-searchbar__icon" aria-hidden="true" />
      <input
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        aria-label={ariaLabel}
        className="nanu-searchbar__input"
      />
      {value && (
        <button
          type="button"
          className="nanu-searchbar__clear"
          onClick={() => onChange("")}
          aria-label="Clear search"
        >
          <X size={15} />
        </button>
      )}
    </div>
  );
}
