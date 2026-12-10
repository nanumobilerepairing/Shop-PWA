import { Outlet } from "react-router-dom";
import { OfflineBanner } from "../../components/pwa/OfflineBanner/OfflineBanner";
import "./AuthLayout.css";

export function AuthLayout() {
  return (
    <div className="nanu-auth-layout">
      <OfflineBanner />
      <main className="nanu-auth-layout__main">
        <Outlet />
      </main>
    </div>
  );
}
