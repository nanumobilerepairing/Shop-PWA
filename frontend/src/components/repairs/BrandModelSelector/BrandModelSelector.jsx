import { useMemo, useState } from "react";
import { useBrands } from "../../../hooks/useBrands";
import { useModels } from "../../../hooks/useModels";
import { useDebounce } from "../../../hooks/useDebounce";
import { SearchableSelect } from "../../common/SearchableSelect/SearchableSelect";
import { AddBrandModal } from "../AddBrandModal/AddBrandModal";
import { AddModelModal } from "../AddModelModal/AddModelModal";
import "./BrandModelSelector.css";

export function BrandModelSelector({
  brandId,
  modelId,
  onBrandChange,
  onModelChange,
  modelError,
  allowAddMissing = true,
  required = true,
}) {
  const [modelSearch, setModelSearch] = useState("");
  const debouncedModelSearch = useDebounce(modelSearch, 280);
  const [addBrandOpen, setAddBrandOpen] = useState(false);
  const [prefillBrandName, setPrefillBrandName] = useState("");
  const [extraCreatedBrand, setExtraCreatedBrand] = useState(null);

  const [addModalOpen, setAddModalOpen] = useState(false);
  const [prefillModelName, setPrefillModelName] = useState("");
  const [extraCreatedModel, setExtraCreatedModel] = useState(null);

  const { data: brands = [], isLoading: brandsLoading } = useBrands();
  const { data: modelsPage, isLoading: modelsLoading } = useModels({
    brandId: brandId ? Number(brandId) : null,
    search: debouncedModelSearch,
    page: 1,
    pageSize: 60,
    enabled: Boolean(brandId),
  });

  const mergedBrands = useMemo(() => {
    if (extraCreatedBrand && !brands.some((b) => String(b.id) === String(extraCreatedBrand.id))) {
      return [...brands, extraCreatedBrand];
    }
    return brands;
  }, [brands, extraCreatedBrand]);

  const brandOptions = useMemo(
    () => mergedBrands.map((b) => ({ value: String(b.id), label: b.brand_name })),
    [mergedBrands]
  );

  const selectedBrand = useMemo(
    () => mergedBrands.find((b) => String(b.id) === String(brandId)) || null,
    [mergedBrands, brandId]
  );

  const modelOptions = useMemo(() => {
    const base = modelsPage?.items || [];
    const list =
      extraCreatedModel &&
      String(extraCreatedModel.brand_id) === String(brandId) &&
      !base.some((m) => m.id === extraCreatedModel.id)
        ? [extraCreatedModel, ...base]
        : base;

    return list.map((m) => ({
      value: String(m.id),
      label: m.model_name,
      sublabel: m.is_custom ? "Custom shop model" : undefined,
    }));
  }, [modelsPage, extraCreatedModel, brandId]);

  const handleBrandSelect = (nextBrandId) => {
    onBrandChange(nextBrandId);
    onModelChange(""); // Reset model whenever brand changes (PRD 9.1 / TC-03)
    setModelSearch("");
  };

  return (
    <div className="nanu-brand-model-grid">
      <SearchableSelect
        label="Mobile Brand"
        required={required}
        placeholder="Select brand (e.g. Vivo, Samsung)"
        searchPlaceholder="Search mobile brand..."
        options={brandOptions}
        value={brandId ? String(brandId) : ""}
        onChange={(val) => handleBrandSelect(val)}
        loading={brandsLoading}
        emptyText={allowAddMissing ? "Brand not listed. Add it below." : "No matching brands found"}
        onAddMissing={
          allowAddMissing
            ? (queryText) => {
                setPrefillBrandName(queryText);
                setAddBrandOpen(true);
              }
            : undefined
        }
        addMissingLabel="Add Missing Brand"
      />

      <SearchableSelect
        label="Mobile Model"
        required={required}
        placeholder={brandId ? "Select phone model..." : "Select a brand first"}
        searchPlaceholder="Search model name..."
        options={modelOptions}
        value={modelId ? String(modelId) : ""}
        onChange={(val) => onModelChange(val)}
        onSearchChange={setModelSearch}
        loading={modelsLoading}
        disabled={!brandId}
        error={modelError}
        emptyText={brandId ? "No models found. Add a missing model below." : "Select a brand first"}
        onAddMissing={
          allowAddMissing && brandId
            ? (queryText) => {
                setPrefillModelName(queryText);
                setAddModalOpen(true);
              }
            : undefined
        }
        addMissingLabel="Add Missing Model"
      />

      {allowAddMissing && (
        <AddBrandModal
          open={addBrandOpen}
          onClose={() => setAddBrandOpen(false)}
          initialBrandName={prefillBrandName}
          onBrandCreated={(created) => {
            setExtraCreatedBrand(created);
            handleBrandSelect(String(created.id));
          }}
        />
      )}

      {allowAddMissing && brandId && (
        <AddModelModal
          open={addModalOpen}
          onClose={() => setAddModalOpen(false)}
          brandId={brandId}
          brandName={selectedBrand?.brand_name}
          initialModelName={prefillModelName}
          onModelCreated={(created) => {
            setModelSearch("");
            setExtraCreatedModel(created);
            onModelChange(String(created.id));
          }}
        />
      )}
    </div>
  );
}
