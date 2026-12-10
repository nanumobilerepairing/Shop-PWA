import { useState } from "react";
import { Outlet } from "react-router-dom";
import { Sidebar } from "../../components/navigation/Sidebar/Sidebar";
import { MobileNavigation } from "../../components/navigation/MobileNavigation/MobileNavigation";
import { OfflineBanner } from "../../components/pwa/OfflineBanner/OfflineBanner";
import "./DashboardLayout.css";

export function DashboardLayout() {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <div className={`nanu-dash-layout ${collapsed ? "is-collapsed" : ""}`}>
      <Sidebar collapsed={collapsed} onToggleCollapse={() => setCollapsed((c) => !c)} />
      <div className="nanu-dash-layout__shell">
        <OfflineBanner />
        <MobileNavigation />
        <main className="nanu-dash-layout__content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
