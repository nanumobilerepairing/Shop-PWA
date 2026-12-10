import { AlertTriangle } from "lucide-react";
import { Button } from "../Button/Button";
import { Modal } from "../Modal/Modal";
import "./ConfirmDialog.css";

export function ConfirmDialog({
  open,
  onClose,
  onConfirm,
  title = "Confirm Action",
  message,
  confirmLabel = "Confirm",
  variant = "danger",
  loading = false,
}) {
  return (
    <Modal
      open={open}
      onClose={onClose}
      title={title}
      maxWidth={440}
      footer={
        <>
          <Button variant="secondary" onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button variant={variant} onClick={onConfirm} loading={loading}>
            {confirmLabel}
          </Button>
        </>
      }
    >
      <div className="nanu-confirm-content">
        <div className={`nanu-confirm-icon nanu-confirm-icon--${variant}`}>
          <AlertTriangle size={22} />
        </div>
        <p className="nanu-confirm-text">{message}</p>
      </div>
    </Modal>
  );
}
