import { useEffect, useState } from "react";
import { AlertTriangle, Smartphone } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { customerService } from "../../../services/customerService";
import { deviceService } from "../../../services/deviceService";
import { useDebounce } from "../../../hooks/useDebounce";
import { BrandModelSelector } from "../BrandModelSelector/BrandModelSelector";
import { Input } from "../../common/Input/Input";
import "./DeviceForm.css";

export function DeviceForm({
  customerId,
  selectedDeviceId,
  onSelectExistingDevice,
  deviceFields,
  onChangeField,
  errors = {},
}) {
  const [imeiWarning, setImeiWarning] = useState(null);
  const debouncedImei = useDebounce(deviceFields.imei_1, 400);

  const { data: customerDevices = [] } = useQuery({
    queryKey: ["customerDevices", customerId],
    queryFn: () => customerService.getDevices(customerId),
    enabled: Boolean(customerId),
  });

  useEffect(() => {
    let active = true;
    const cleaned = (debouncedImei || "").replace(/[\s-]+/g, "");
    if (cleaned.length < 10 || selectedDeviceId) {
      setImeiWarning(null);
      return () => {};
    }
    deviceService
      .lookupByImei(cleaned)
      .then((res) => {
        if (!active) return;
        setImeiWarning(res?.has_active_repair ? res.warning : null);
      })
      .catch(() => {
        if (active) setImeiWarning(null);
      });
    return () => {
      active = false;
    };
  }, [debouncedImei, selectedDeviceId]);

  return (
    <div className="nanu-device-form">
      {customerDevices.length > 0 && (
        <div className="nanu-existing-devices">
          <p className="field-label">Previously Registered Devices for This Customer</p>
          <div className="nanu-existing-devices__list">
            {customerDevices.map((dev) => {
              const isSelected = selectedDeviceId === dev.id;
              return (
                <button
                  key={dev.id}
                  type="button"
                  className={`nanu-device-chip ${isSelected ? "is-selected" : ""}`}
                  onClick={() => onSelectExistingDevice(isSelected ? null : dev)}
                >
                  <Smartphone size={15} />
                  <span>
                    {dev.brand_name} {dev.model_name}
                    {dev.colour ? ` (${dev.colour})` : ""}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {selectedDeviceId ? (
        <div className="nanu-selected-device-note">
          Using customer&apos;s existing registered device. Click the chip again to register a different phone.
        </div>
      ) : (
        <>
          <BrandModelSelector
            brandId={deviceFields.brand_id}
            modelId={deviceFields.model_id}
            onBrandChange={(val) => onChangeField("brand_id", val)}
            onModelChange={(val) => onChangeField("model_id", val)}
            modelError={errors.model_id}
          />

          <div className="grid-3">
            <Input
              label="IMEI 1 (Optional)"
              value={deviceFields.imei_1}
              onChange={(e) => onChangeField("imei_1", e.target.value)}
              placeholder="15-digit IMEI number"
              error={errors.imei_1}
            />
            <Input
              label="IMEI 2 (Optional)"
              value={deviceFields.imei_2}
              onChange={(e) => onChangeField("imei_2", e.target.value)}
              placeholder="Secondary SIM IMEI"
              error={errors.imei_2}
            />
            <Input
              label="Device Colour (Optional)"
              value={deviceFields.colour}
              onChange={(e) => onChangeField("colour", e.target.value)}
              placeholder="e.g. Midnight Black"
            />
          </div>

          {imeiWarning && (
            <div className="nanu-imei-warning" role="alert">
              <AlertTriangle size={18} />
              <span>{imeiWarning}</span>
            </div>
          )}
        </>
      )}
    </div>
  );
}
