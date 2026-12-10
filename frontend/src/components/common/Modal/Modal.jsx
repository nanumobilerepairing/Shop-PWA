import { useEffect } from "react";
import { createPortal } from "react-dom";
import { X } from "lucide-react";
import "./Modal.css";

export function Modal({ open, onClose, title, subtitle, children, footer, maxWidth = 520 }) {
  useEffect(() => {
    if (!open) return undefined;
    const onKeyDown = (e) => {
      if (e.key === "Escape") onClose?.();
    };
    document.addEventListener("keydown", onKeyDown);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKeyDown);
      document.body.style.overflow = "";
    };
  }, [open, onClose]);

  if (!open) return null;

  return createPortal(
    <div className="nanu-modal-backdrop" role="dialog" aria-modal="true" onClick={onClose}>
      <div
        className="nanu-modal-card"
        style={{ maxWidth: `${maxWidth}px` }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="nanu-modal-header">
          <div>
            <h3 className="nanu-modal-title">{title}</h3>
            {subtitle && <p className="nanu-modal-subtitle">{subtitle}</p>}
          </div>
          <button type="button" className="nanu-modal-close" onClick={onClose} aria-label="Close modal">
            <X size={18} />
          </button>
        </div>
        <div className="nanu-modal-body">{children}</div>
        {footer && <div className="nanu-modal-footer">{footer}</div>}
      </div>
    </div>,
    document.body
  );
}
