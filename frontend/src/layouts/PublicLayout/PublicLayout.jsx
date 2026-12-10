import { Outlet } from "react-router-dom";
import { Navbar } from "../../components/navigation/Navbar/Navbar";
import { OfflineBanner } from "../../components/pwa/OfflineBanner/OfflineBanner";
import "./PublicLayout.css";

export function PublicLayout() {
  return (
    <div className="nanu-public-layout">
      <OfflineBanner />
      <Navbar />
      <main className="nanu-public-layout__main">
        <Outlet />
      </main>
    </div>
  );
}
