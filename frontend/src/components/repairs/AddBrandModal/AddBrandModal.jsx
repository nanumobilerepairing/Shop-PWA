import { useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { catalogueService } from "../../../services/catalogueService";
import { extractErrorMessage } from "../../../services/apiClient";
import { Modal } from "../../common/Modal/Modal";
import { Input } from "../../common/Input/Input";
import { Button } from "../../common/Button/Button";
import "./AddBrandModal.css";

export function AddBrandModal({
  open,
  onClose,
  initialBrandName = "",
  onBrandCreated,
}) {
  const queryClient = useQueryClient();
  const [brandName, setBrandName] = useState(initialBrandName);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (open) {
      setBrandName(initialBrandName || "");
      setError("");
    }
  }, [open, initialBrandName]);

  const handleSave = async (e) => {
    e?.preventDefault?.();
    e?.stopPropagation?.();
    setError("");
    if (!brandName.trim()) {
      setError("Please enter the mobile brand name.");
      return;
    }

    setSubmitting(true);
    try {
      const created = await catalogueService.createBrand({
        brand_name: brandName.trim(),
        is_active: true,
      });
      await queryClient.invalidateQueries({ queryKey: ["brands"] });
      toast.success(`Added brand ${created.brand_name}`);
      onBrandCreated?.(created);
      onClose();
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to add brand."));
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
      title="Add Missing Mobile Brand"
      subtitle="Save a new mobile brand permanently to the shop catalogue."
      maxWidth={440}
    >
      <div className="nanu-add-brand-form" onKeyDown={handleKeyDown}>
        {error && (
          <div className="nanu-add-brand-error" role="alert">
            {error}
          </div>
        )}
        <Input
          label="Brand Name"
          required
          value={brandName}
          onChange={(e) => setBrandName(e.target.value)}
          placeholder="e.g. Nothing / CMF / HMD"
          autoFocus
        />
        <div className="nanu-add-brand-actions">
          <Button type="button" variant="secondary" onClick={onClose} disabled={submitting}>
            Cancel
          </Button>
          <Button type="button" variant="primary" loading={submitting} onClick={handleSave}>
            Save &amp; Select Brand
          </Button>
        </div>
      </div>
    </Modal>
  );
}
