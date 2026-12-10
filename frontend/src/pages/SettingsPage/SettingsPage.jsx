import { useRef, useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { FileSpreadsheet, Moon, Plus, Sun, Upload, X } from "lucide-react";
import toast from "react-hot-toast";
import { useAuth } from "../../hooks/useAuth";
import { useTheme } from "../../hooks/useTheme";
import { useBrands } from "../../hooks/useBrands";
import { useServiceCategories } from "../../hooks/useRepairs";
import { catalogueService } from "../../services/catalogueService";
import { repairService } from "../../services/repairService";
import { extractErrorMessage } from "../../services/apiClient";
import { formatDate } from "../../utils/formatDate";
import { Input } from "../../components/common/Input/Input";
import { Button } from "../../components/common/Button/Button";
import "./SettingsPage.css";

export function SettingsPage() {
  const queryClient = useQueryClient();
  const { role } = useAuth();
  const { theme, setTheme } = useTheme();
  const isAuthorized = role === "owner" || role === "employee";

  const { data: brands = [] } = useBrands("", false);
  const { data: categories = [] } = useServiceCategories(false);
  const { data: importLogs = [] } = useQuery({
    queryKey: ["catalogueImportLogs"],
    queryFn: () => catalogueService.listImportLogs(),
  });

  const [newBrand, setNewBrand] = useState("");
  const [addingBrand, setAddingBrand] = useState(false);

  const [newCategory, setNewCategory] = useState({ service_name: "", default_price: "" });
  const [addingCategory, setAddingCategory] = useState(false);

  const fileInputRef = useRef(null);
  const [csvFile, setCsvFile] = useState(null);
  const [importingCsv, setImportingCsv] = useState(false);

  const handleAddBrand = async (e) => {
    e.preventDefault();
    if (!newBrand.trim()) return;
    setAddingBrand(true);
    try {
      await catalogueService.createBrand({ brand_name: newBrand.trim(), is_active: true });
      await queryClient.invalidateQueries({ queryKey: ["brands"] });
      setNewBrand("");
      toast.success("Mobile brand added.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to add brand."));
    } finally {
      setAddingBrand(false);
    }
  };

  const handleAddCategory = async (e) => {
    e.preventDefault();
    if (!newCategory.service_name.trim()) return;
    setAddingCategory(true);
    try {
      await repairService.createServiceCategory({
        service_name: newCategory.service_name.trim(),
        default_price: newCategory.default_price !== "" ? Number(newCategory.default_price) : null,
      });
      await queryClient.invalidateQueries({ queryKey: ["serviceCategories"] });
      setNewCategory({ service_name: "", default_price: "" });
      toast.success("Service category added.");
    } catch (err) {
      toast.error(extractErrorMessage(err, "Unable to add service category."));
    } finally {
      setAddingCategory(false);
    }
  };

  const handleCsvImport = async (e) => {
    e.preventDefault();
    if (!csvFile) return;
    setImportingCsv(true);
    try {
      const res = await catalogueService.importCsv(csvFile, "settings_csv_import");
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["brands"] }),
        queryClient.invalidateQueries({ queryKey: ["models"] }),
        queryClient.invalidateQueries({ queryKey: ["catalogueImportLogs"] }),
      ]);
      setCsvFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      toast.success(`Imported: ${res.inserted_count} new, ${res.updated_count} updated, ${res.skipped_count} skipped.`);
    } catch (err) {
      toast.error(extractErrorMessage(err, "CSV import failed."));
    } finally {
      setImportingCsv(false);
    }
  };

  return (
    <div className="nanu-settings-page">
      <div className="page-header">
        <div>
          <h1 className="page-title">Settings</h1>
          <p className="page-subtitle">Appearance preferences, mobile catalogue, and service categories.</p>
        </div>
      </div>

      <section className="card nanu-settings-card">
        <h2 className="section-heading">Appearance &amp; Theme</h2>
        <div className="nanu-theme-toggle-row">
          <Button
            variant={theme === "light" ? "primary" : "secondary"}
            onClick={() => setTheme("light")}
            icon={<Sun size={16} />}
          >
            Warm Light Mode
          </Button>
          <Button
            variant={theme === "dark" ? "primary" : "secondary"}
            onClick={() => setTheme("dark")}
            icon={<Moon size={16} />}
          >
            Dark Mode
          </Button>
        </div>
      </section>

      {isAuthorized && (
        <div className="grid-2">
          <section className="card nanu-settings-card">
            <h2 className="section-heading">Mobile Brand Management ({brands.length})</h2>
            <form onSubmit={handleAddBrand} className="nanu-inline-add">
              <Input
                placeholder="Add new brand (e.g. Nothing)"
                value={newBrand}
                onChange={(e) => setNewBrand(e.target.value)}
              />
              <Button type="submit" variant="primary" loading={addingBrand} icon={<Plus size={16} />}>
                Add Brand
              </Button>
            </form>
            <div className="nanu-brand-tags">
              {brands.map((b) => (
                <span key={b.id} className="nanu-dash-chip">
                  {b.brand_name}
                </span>
              ))}
            </div>
          </section>

          <section className="card nanu-settings-card">
            <h2 className="section-heading">CSV Catalogue Import</h2>
            <p className="field-hint">
              Upload an approved CSV (<code>brand</code>, <code>model_name</code>). Custom shop models are always preserved.
            </p>
            <form onSubmit={handleCsvImport} className="nanu-csv-form">
              <div className={`nanu-file-picker ${csvFile ? "has-file" : ""}`}>
                <label className="nanu-file-picker__label">
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".csv,text/csv"
                    className="nanu-file-picker__native"
                    onChange={(e) => setCsvFile(e.target.files?.[0] || null)}
                  />
                  <span className="nanu-file-picker__btn">
                    <FileSpreadsheet size={16} />
                    <span>{csvFile ? "Change File" : "Choose CSV File"}</span>
                  </span>
                  <span className="nanu-file-picker__name">
                    {csvFile ? csvFile.name : "No file selected (.csv)"}
                  </span>
                </label>
                {csvFile && (
                  <button
                    type="button"
                    className="nanu-file-picker__clear"
                    aria-label="Clear selected CSV file"
                    onClick={() => {
                      setCsvFile(null);
                      if (fileInputRef.current) fileInputRef.current.value = "";
                    }}
                  >
                    <X size={14} />
                  </button>
                )}
              </div>
              <Button type="submit" variant="primary" disabled={!csvFile} loading={importingCsv} icon={<Upload size={16} />}>
                Import Catalogue CSV
              </Button>
            </form>

            {importLogs.length > 0 && (
              <div className="nanu-import-logs">
                <span className="field-label">Recent Imports</span>
                {importLogs.slice(0, 4).map((log) => (
                  <div key={log.id} className="nanu-cell-sub">
                    {formatDate(log.created_at, { includeTime: true })} — +{log.inserted_count} new, {log.updated_count} updated, {log.skipped_count} skipped
                  </div>
                ))}
              </div>
            )}
          </section>
        </div>
      )}

      <section className="card nanu-settings-card">
        <h2 className="section-heading">Service Categories ({categories.length})</h2>
        {isAuthorized && (
          <form onSubmit={handleAddCategory} className="nanu-inline-add">
            <Input
              placeholder="New service category name"
              value={newCategory.service_name}
              onChange={(e) => setNewCategory((p) => ({ ...p, service_name: e.target.value }))}
            />
            <Input
              type="number"
              min="0"
              step="any"
              placeholder="Default price (₹, optional)"
              value={newCategory.default_price}
              onChange={(e) => setNewCategory((p) => ({ ...p, default_price: e.target.value }))}
            />
            <Button type="submit" variant="primary" loading={addingCategory} icon={<Plus size={16} />}>
              Add Category
            </Button>
          </form>
        )}
        <div className="nanu-brand-tags">
          {categories.map((c) => (
            <span key={c.id} className="nanu-dash-chip">
              {c.service_name}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
