import { forwardRef, useId } from "react";
import "./Input.css";

export const Input = forwardRef(function Input(
  {
    label,
    required = false,
    error,
    hint,
    leftIcon = null,
    rightElement = null,
    as = "input",
    className = "",
    id: providedId,
    ...props
  },
  ref
) {
  const autoId = useId();
  const id = providedId || autoId;
  const Component = as;

  return (
    <div className={`nanu-field ${className}`.trim()}>
      {label && (
        <label htmlFor={id} className="field-label">
          <span>{label}</span>
          {required && <span className="field-required">*</span>}
        </label>
      )}
      <div className={`nanu-input-wrap ${error ? "nanu-input-wrap--error" : ""}`}>
        {leftIcon && <span className="nanu-input-left">{leftIcon}</span>}
        <Component
          ref={ref}
          id={id}
          className={`nanu-input ${as === "textarea" ? "nanu-textarea" : ""} ${leftIcon ? "nanu-input--has-left" : ""}`}
          aria-invalid={Boolean(error)}
          {...props}
        />
        {props.type === "date" && !props.value && (
          <span className="nanu-date-mobile-hint" aria-hidden="true">
            Select date
          </span>
        )}
        {rightElement && <span className="nanu-input-right">{rightElement}</span>}
      </div>
      {error ? (
        <p className="field-error" role="alert">
          {error}
        </p>
      ) : hint ? (
        <p className="field-hint">{hint}</p>
      ) : null}
    </div>
  );
});
