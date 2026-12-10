import { Download } from "lucide-react";
import { Button } from "../../common/Button/Button";
import "./ExportMenu.css";

export function ExportMenu({ onExport, loading = false }) {
  return (
    <div className="nanu-export-menu">
      <Button variant="secondary" size="sm" disabled={loading} onClick={() => onExport("csv")} icon={<Download size={15} />}>
        CSV
      </Button>
      <Button variant="secondary" size="sm" disabled={loading} onClick={() => onExport("excel")} icon={<Download size={15} />}>
        Excel
      </Button>
      <Button variant="primary" size="sm" disabled={loading} onClick={() => onExport("pdf")} icon={<Download size={15} />}>
        PDF
      </Button>
    </div>
  );
}
