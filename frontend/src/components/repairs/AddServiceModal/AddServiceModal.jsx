import { useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { repairService } from "../../../services/repairService";
import { extractErrorMessage } from "../../../services/apiClient";
import { Modal } from "../../common/Modal/Modal";
import { Input } from "../../common/Input/Input";
import { Button } from "../../common/Button/Button";
import "./AddServiceModal.css";

export function AddServiceModal({
  open,
  onClose,
  initialServiceName = "",
  onServiceCreated,
}) {
  const queryClient = useQueryClient();
  const [serviceName, setServiceName] = useState(initialServiceName);
  const [defaultPrice, setDefaultPrice] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (open) {
      setServiceName(initialServiceName || "");
      setDefaultPrice("");
      setError("");
    }
  }, [open, initialServiceName]);

  const handleSave = async (e) => {
    e?.preventDefault?.();
    e?.stopPropagation?.();
    setError("");
    if (!serviceName.trim()) {
      setError("Please enter the repair service name.");
      return;
    }
    if (defaultPrice !== "" && Number(defaultPrice) < 0) {
      setError("Default price cannot be negative.");
      return;
    }

    setSubmitting(true);
    try {
      const created = await repairService.createServiceCategory({
        service_name: serviceName.trim(),
        default_price: defaultPrice !== "" ? Number(defaultPrice) : null,
        is_active: true,
      });
      await queryClient.invalidateQueries({ queryKey: ["serviceCategories"] });
      toast.success(`Added service ${created.service_name}`);
      onServiceCreated?.(created);
      onClose();
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to add service category."));
    } finally {
      setSubmitting(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      e.stopPropagation();
      handleSave(e);
    }
  };

  return (
    <Modal
      open={open}
      onClose={onClose}
      title="Add Missing Repair Service"
      subtitle="Save a new repair service category permanently to the shop catalogue."
      maxWidth={440}
    >
      <div className="nanu-add-service-form" onKeyDown={handleKeyDown}>
        {error && (
          <div className="nanu-add-service-error" role="alert">
            {error}
          </div>
        )}
        <Input
          label="Service Name"
          required
          value={serviceName}
          onChange={(e) => setServiceName(e.target.value)}
          placeholder="e.g. Face ID Flex Repair / Hinge Replacement"
          autoFocus
        />
        <Input
          label="Default Price (₹, Optional)"
          type="number"
          min="0"
          step="0.01"
          value={defaultPrice}
          onChange={(e) => setDefaultPrice(e.target.value)}
          placeholder="e.g. 1500"
        />
        <div className="nanu-add-service-actions">
          <Button type="button" variant="secondary" onClick={onClose} disabled={submitting}>
            Cancel
          </Button>
          <Button type="button" variant="primary" loading={submitting} onClick={handleSave}>
            Save &amp; Select Service
          </Button>
        </div>
      </div>
    </Modal>
  );
}
