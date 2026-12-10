import { useState } from "react";
import toast from "react-hot-toast";
import { repairService } from "../services/repairService";
import { extractErrorMessage } from "../services/apiClient";
import { downloadFile } from "../utils/downloadFile";

/**
 * Shared hook to download a repair job's branded customer bill PDF with loading & toast feedback.
 */
export function useRepairBillDownload() {
  const [downloadingBillId, setDownloadingBillId] = useState(null);

  const downloadBill = async (repair) => {
    if (!repair?.id || downloadingBillId) return;
    setDownloadingBillId(repair.id);
    try {
      const response = await repairService.exportBillPdf(repair.id);
      const safeRef = String(repair.repair_reference || repair.id).replace(/[^a-zA-Z0-9_-]/g, "_");
      downloadFile(response.data, `Nanu_Bill_${safeRef}.pdf`);
      toast.success("Customer bill PDF downloaded.");
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setDownloadingBillId(null);
    }
  };

  return { downloadingBillId, downloadBill };
}
