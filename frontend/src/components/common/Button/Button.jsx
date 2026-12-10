import "./Button.css";

export function Button({
  children,
  variant = "primary",
  size = "md",
  loading = false,
  disabled = false,
  fullWidth = false,
  icon = null,
  type = "button",
  className = "",
  ...props
}) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      className={`nanu-btn nanu-btn--${variant} nanu-btn--${size} ${fullWidth ? "nanu-btn--full" : ""} ${className}`.trim()}
      {...props}
    >
      {loading ? <span className="nanu-btn__spinner" aria-hidden="true" /> : icon ? <span className="nanu-btn__icon">{icon}</span> : null}
      <span>{children}</span>
    </button>
  );
}
