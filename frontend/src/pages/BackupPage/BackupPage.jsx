import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { DatabaseBackup, Download, ShieldCheck } from "lucide-react";
import toast from "react-hot-toast";
import { backupService } from "../../services/backupService";
import { extractErrorMessage } from "../../services/apiClient";
import { formatDate } from "../../utils/formatDate";
import { Button } from "../../components/common/Button/Button";
import { StatusBadge } from "../../components/common/StatusBadge/StatusBadge";
import { EmptyState } from "../../components/common/EmptyState/EmptyState";
import { ConfirmDialog } from "../../components/common/ConfirmDialog/ConfirmDialog";
import { Skeleton } from "../../components/common/Skeleton/Skeleton";
import { MascotIllustration } from "../../components/mascot/MascotIllustration/MascotIllustration";
import "./BackupPage.css";

function formatBytes(bytes) {
  if (!bytes) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export function BackupPage() {
  const queryClient = useQueryClient();
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [triggering, setTriggering] = useState(false);

  const { data: backups = [], isLoading, error } = useQuery({
    queryKey: ["backups"],
    queryFn: () => backupService.list(),
  });

  const latestSuccess = backups.find((b) => b.status === "success");

  const handleTriggerBackup = async () => {
    setTriggering(true);
    try {
      await backupService.trigger("manual");
      await queryClient.invalidateQueries({ queryKey: ["backups"] });
      toast.success("Encrypted cloud backup completed.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Backup operation failed."));
    } finally {
      setTriggering(false);
      setConfirmOpen(false);
    }
  };

  const handleDownload = async (backupId) => {
    try {
      const res = await backupService.getDownloadUrl(backupId);
      window.open(res.download_url, "_blank", "noopener,noreferrer");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to create download URL."));
    }
  };

  return (
    <div className="nanu-backup-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Encrypted Cloud Backups</h1>
          <p className="page-subtitle">Owner-controlled database snapshots encrypted before upload to private Supabase Storage.</p>
        </div>
        <Button
          variant="primary"
          onClick={() => setConfirmOpen(true)}
          loading={triggering}
          icon={<DatabaseBackup size={16} />}
        >
          Run Manual Backup
        </Button>
      </div>

      <div className="card nanu-backup-hero">
        <div>
          <div className="nanu-backup-hero__badge">
            <ShieldCheck size={17} />
            <span>3-Layer Data Protection Active</span>
          </div>
          <h2 className="section-heading" style={{ marginTop: 8 }}>
            Last Successful Backup:{" "}
            {latestSuccess ? formatDate(latestSuccess.completed_at, { includeTime: true }) : "None recorded yet"}
          </h2>
          <p className="page-subtitle">
            Automated daily backups run at 2:00 AM IST via GitHub Actions (7 daily, 4 weekly, 3 monthly retention). Full restoration is executed offline via verified CLI (`scripts/restore_database.py`) to prevent accidental production wipes.
          </p>
        </div>
        <MascotIllustration pose="default" size="sm" alt="Owner protecting shop backups" />
      </div>

      {isLoading ? (
        <div className="nanu-details-loading">
          <Skeleton height={68} />
          <Skeleton height={68} />
        </div>
      ) : error ? (
        <div className="card nanu-dash-error">{extractErrorMessage(error)}</div>
      ) : backups.length === 0 ? (
        <EmptyState
          pose="default"
          title="No backups recorded yet"
          description="Click Run Manual Backup above to create your first encrypted snapshot."
        />
      ) : (
        <div className="nanu-backup-list">
          {backups.map((b) => (
            <div key={b.id} className="card nanu-backup-item">
              <div className="nanu-backup-item__meta">
                <div className="nanu-backup-item__top">
                  <strong className="nanu-cap">{b.backup_type} Backup</strong>
                  <StatusBadge
                    type="custom"
                    customLabel={b.status}
                    customTone={b.status === "success" ? "success" : b.status === "failed" ? "danger" : "warning"}
                  />
                </div>
                <p className="nanu-cell-sub">
                  Started: {formatDate(b.started_at, { includeTime: true })} • Size: {formatBytes(b.file_size)}
                </p>
                {b.checksum && <p className="nanu-cell-sub">SHA-256: {b.checksum.slice(0, 24)}...</p>}
                {b.error_message && <p className="field-error">{b.error_message}</p>}
              </div>

              {b.status === "success" && (
                <Button variant="secondary" size="sm" onClick={() => handleDownload(b.id)} icon={<Download size={15} />}>
                  Download Encrypted (.enc)
                </Button>
              )}
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog
        open={confirmOpen}
        onClose={() => setConfirmOpen(false)}
        onConfirm={handleTriggerBackup}
        variant="primary"
        title="Run Encrypted Manual Backup?"
        message="This will export a compressed, Fernet-encrypted snapshot of all shop records and upload it to your private backup bucket."
        confirmLabel="Start Backup"
        loading={triggering}
      />
    </div>
  );
}
