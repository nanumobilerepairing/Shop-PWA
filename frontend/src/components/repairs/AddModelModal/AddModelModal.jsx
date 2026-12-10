import { useEffect, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import toast from "react-hot-toast";
import { catalogueService } from "../../../services/catalogueService";
import { extractErrorMessage } from "../../../services/apiClient";
import { Modal } from "../../common/Modal/Modal";
import { Input } from "../../common/Input/Input";
import { Button } from "../../common/Button/Button";
import "./AddModelModal.css";

export function AddModelModal({
  open,
  onClose,
  brandId,
  brandName,
  initialModelName = "",
  onModelCreated,
}) {
  const queryClient = useQueryClient();
  const [modelName, setModelName] = useState(initialModelName);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (open) {
      setModelName(initialModelName || "");
      setError("");
    }
  }, [open, initialModelName]);

  const handleSave = async (e) => {
    e?.preventDefault?.();
    e?.stopPropagation?.();
    setError("");
    if (!modelName.trim()) {
      setError("Please enter the phone model name.");
      return;
    }

    setSubmitting(true);
    try {
      const created = await catalogueService.createModel({
        brand_id: Number(brandId),
        model_name: modelName.trim(),
        is_custom: true,
      });
      await queryClient.invalidateQueries({ queryKey: ["models"] });
      toast.success(`Added ${created.brand_name} ${created.model_name}`);
      onModelCreated?.(created);
      onClose();
    } catch (err) {
      setError(extractErrorMessage(err, "Unable to add model."));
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
      title="Add Missing Phone Model"
      subtitle={`Brand: ${brandName || "Selected Brand"}`}
      maxWidth={440}
    >
      <div className="nanu-add-model-form" onKeyDown={handleKeyDown}>
        {error && (
          <div className="nanu-add-model-error" role="alert">
            {error}
          </div>
        )}
        <Input label="Selected Brand" value={brandName || ""} disabled />
        <Input
          label="Model Name"
          required
          value={modelName}
          onChange={(e) => setModelName(e.target.value)}
          placeholder="e.g. Z11x 5G / Galaxy A15 5G"
          autoFocus
        />
        <div className="nanu-add-model-actions">
          <Button type="button" variant="secondary" onClick={onClose} disabled={submitting}>
            Cancel
          </Button>
          <Button type="button" variant="primary" loading={submitting} onClick={handleSave}>
            Save &amp; Select Model
          </Button>
        </div>
      </div>
    </Modal>
  );
}
