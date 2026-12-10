import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { RotateCcw, Trash2 } from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../hooks/useAuth";
import { reportService } from "../../services/reportService";
import { extractErrorMessage } from "../../services/apiClient";
import { formatDate } from "../../utils/formatDate";
import { Button } from "../../components/common/Button/Button";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { ConfirmDialog } from "../../components/common/ConfirmDialog/ConfirmDialog";
import { Skeleton } from "../../components/common/Skeleton/Skeleton";
import "./RecycleBinPage.css";

export function RecycleBinPage() {
  const queryClient = useQueryClient();
  const { role } = useAuth();
  const isOwner = role === "owner";

  const [restoreTarget, setRestoreTarget] = useState(null);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [acting, setActing] = useState(false);

  const { data: items = [], isLoading, error } = useQuery({
    queryKey: ["recycleBin"],
    queryFn: () => reportService.listRecycleBin(),
  });

  const refreshAll = async () => {
    await Promise.all([
      queryClient.invalidateQueries({ queryKey: ["recycleBin"] }),
      queryClient.invalidateQueries({ queryKey: ["repairs"] }),
      queryClient.invalidateQueries({ queryKey: ["customers"] }),
    ]);
  };

  const handleRestore = async () => {
    if (!restoreTarget) return;
    setActing(true);
    try {
      await reportService.restoreFromRecycleBin(restoreTarget.entity_type, restoreTarget.entity_id);
      await refreshAll();
      toast.success("Record restored successfully.");
      setRestoreTarget(null);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to restore record."));
    } finally {
      setActing(false);
    }
  };

  const handlePermanentDelete = async () => {
    if (!deleteTarget) return;
    setActing(true);
    try {
      await reportService.permanentDelete(deleteTarget.entity_type, deleteTarget.entity_id);
      await refreshAll();
      toast.success("Record permanently deleted.");
      setDeleteTarget(null);
    } catch (err) {
      toast.error(extractErrorMessage(err, "Cannot permanently delete this record."));
    } finally {
      setActing(false);
    }
  };

  return (
    <div className="nanu-recycle-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Recycle Bin</h1>
          <p className="page-subtitle">
            Soft-deleted records remain recoverable until their retention expiry. Records with financial history cannot be permanently erased.
          </p>
        </div>
      </div>

      {isLoading ? (
        <div className="nanu-details-loading">
          <Skeleton height={64} />
          <Skeleton height={64} />
        </div>
      ) : error ? (
        <div className="card nanu-dash-error">{extractErrorMessage(error)}</div>
      ) : items.length === 0 ? (
        <EmptyState
          pose="default"
          title="Recycle Bin is empty"
          description="Deleted repairs, customers, and devices will appear here during the retention window."
        />
      ) : (
        <div className="nanu-recycle-list">
          {items.map((item) => (
            <div key={`${item.entity_type}-${item.entity_id}`} className="card nanu-recycle-item">
              <div>
                <span className="nanu-recycle-type">{item.entity_type.replace("_", " ")}</span>
                <h3 className="nanu-recycle-label">{item.display_label}</h3>
                <p className="nanu-cell-sub">
                  Deleted: {formatDate(item.deleted_at, { includeTime: true })} • Expires:{" "}
                  {formatDate(item.expires_at)}
                </p>
              </div>
              <div className="nanu-row-actions">
                <Button
                  variant="primary"
                  size="sm"
                  onClick={() => setRestoreTarget(item)}
                  icon={<RotateCcw size={15} />}
                >
                  Restore
                </Button>
                {isOwner && (
                  <Button
                    variant="danger"
                    size="sm"
                    onClick={() => setDeleteTarget(item)}
                    icon={<Trash2 size={15} />}
                  >
                    Permanent Delete
                  </Button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog
        open={Boolean(restoreTarget)}
        onClose={() => setRestoreTarget(null)}
        onConfirm={handleRestore}
        variant="primary"
        title="Restore Record?"
        message={`Restore "${restoreTarget?.display_label}" back to active records?`}
        confirmLabel="Restore Record"
        loading={acting}
      />

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handlePermanentDelete}
        variant="danger"
        title="Permanently Delete Record?"
        message={`This cannot be undone. "${deleteTarget?.display_label}" will be removed permanently if no financial transactions depend on it.`}
        confirmLabel="Delete Permanently"
        loading={acting}
      />
    </div>
  );
}
