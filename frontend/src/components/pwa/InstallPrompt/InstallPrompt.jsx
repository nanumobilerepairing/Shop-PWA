import { useEffect, useState } from "react";
import { Download } from "lucide-react";
import { Button } from "../../common/Button/Button";
import "./InstallPrompt.css";

export function InstallPrompt({ compact = false }) {
  const [deferredPrompt, setDeferredPrompt] = useState(null);
  const [installed, setInstalled] = useState(false);

  useEffect(() => {
    const handleBeforeInstall = (e) => {
      e.preventDefault();
      setDeferredPrompt(e);
    };
    const handleInstalled = () => {
      setDeferredPrompt(null);
      setInstalled(true);
    };

    window.addEventListener("beforeinstallprompt", handleBeforeInstall);
    window.addEventListener("appinstalled", handleInstalled);
    return () => {
      window.removeEventListener("beforeinstallprompt", handleBeforeInstall);
      window.removeEventListener("appinstalled", handleInstalled);
    };
  }, []);

  if (!deferredPrompt || installed) return null;

  const handleInstall = async () => {
    deferredPrompt.prompt();
    const choice = await deferredPrompt.userChoice;
    if (choice?.outcome === "accepted") {
      setDeferredPrompt(null);
    }
  };

  return (
    <Button
      variant={compact ? "secondary" : "primary"}
      size={compact ? "sm" : "md"}
      onClick={handleInstall}
      icon={<Download size={16} />}
      className="nanu-install-btn"
    >
      Install App
    </Button>
  );
}
