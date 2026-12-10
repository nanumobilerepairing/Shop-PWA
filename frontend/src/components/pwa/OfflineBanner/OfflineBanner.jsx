import { WifiOff } from "lucide-react";
import { useOnlineStatus } from "../../../hooks/useOnlineStatus";
import "./OfflineBanner.css";

export function OfflineBanner() {
  const isOnline = useOnlineStatus();
  if (isOnline) return null;

  return (
    <div className="nanu-offline-banner" role="alert">
      <WifiOff size={16} />
      <span>You are currently offline. Saving changes is disabled until connection is restored.</span>
    </div>
  );
}
