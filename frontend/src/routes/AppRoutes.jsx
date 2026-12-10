import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router-dom";
import { Loader } from "../components/common/Loader/Loader";
import { PublicLayout } from "../layouts/PublicLayout/PublicLayout";
import { AuthLayout } from "../layouts/AuthLayout/AuthLayout";
import { DashboardLayout } from "../layouts/DashboardLayout/DashboardLayout";
import { ProtectedRoute } from "./ProtectedRoute";
import { PublicRoute } from "./PublicRoute";
import { RoleGuard } from "./RoleGuard";

const LandingPage = lazy(() => import("../pages/LandingPage/LandingPage").then((m) => ({ default: m.LandingPage })));
const LoginPage = lazy(() => import("../pages/LoginPage/LoginPage").then((m) => ({ default: m.LoginPage })));
const ForgotPasswordPage = lazy(() =>
  import("../pages/ForgotPasswordPage/ForgotPasswordPage").then((m) => ({ default: m.ForgotPasswordPage }))
);
const DashboardPage = lazy(() =>
  import("../pages/DashboardPage/DashboardPage").then((m) => ({ default: m.DashboardPage }))
);
const NewRepairPage = lazy(() =>
  import("../pages/NewRepairPage/NewRepairPage").then((m) => ({ default: m.NewRepairPage }))
);
const ActiveServicesPage = lazy(() =>
  import("../pages/ActiveServicesPage/ActiveServicesPage").then((m) => ({ default: m.ActiveServicesPage }))
);
const RepairDetailsPage = lazy(() =>
  import("../pages/RepairDetailsPage/RepairDetailsPage").then((m) => ({ default: m.RepairDetailsPage }))
);
const EditRepairPage = lazy(() =>
  import("../pages/EditRepairPage/EditRepairPage").then((m) => ({ default: m.EditRepairPage }))
);
const PaymentsPage = lazy(() =>
  import("../pages/PaymentsPage/PaymentsPage").then((m) => ({ default: m.PaymentsPage }))
);
const CustomersPage = lazy(() =>
  import("../pages/CustomersPage/CustomersPage").then((m) => ({ default: m.CustomersPage }))
);
const CustomerDetailsPage = lazy(() =>
  import("../pages/CustomerDetailsPage/CustomerDetailsPage").then((m) => ({ default: m.CustomerDetailsPage }))
);
const AllRecordsPage = lazy(() =>
  import("../pages/AllRecordsPage/AllRecordsPage").then((m) => ({ default: m.AllRecordsPage }))
);
const ReportsPage = lazy(() =>
  import("../pages/ReportsPage/ReportsPage").then((m) => ({ default: m.ReportsPage }))
);
const RecycleBinPage = lazy(() =>
  import("../pages/RecycleBinPage/RecycleBinPage").then((m) => ({ default: m.RecycleBinPage }))
);
const AuditLogsPage = lazy(() =>
  import("../pages/AuditLogsPage/AuditLogsPage").then((m) => ({ default: m.AuditLogsPage }))
);
const BackupPage = lazy(() => import("../pages/BackupPage/BackupPage").then((m) => ({ default: m.BackupPage })));
const SettingsPage = lazy(() =>
  import("../pages/SettingsPage/SettingsPage").then((m) => ({ default: m.SettingsPage }))
);
const NotFoundPage = lazy(() =>
  import("../pages/NotFoundPage/NotFoundPage").then((m) => ({ default: m.NotFoundPage }))
);

export function AppRoutes() {
  return (
    <Suspense fallback={<Loader fullScreen label="Loading page..." />}>
      <Routes>
        <Route element={<PublicLayout />}>
          <Route path="/" element={<LandingPage />} />
        </Route>

        <Route element={<PublicRoute redirectAuthenticated />}>
          <Route element={<AuthLayout />}>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          </Route>
        </Route>

        <Route element={<ProtectedRoute />}>
          <Route element={<DashboardLayout />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/repairs/new" element={<NewRepairPage />} />
            <Route path="/repairs/active" element={<ActiveServicesPage />} />
            <Route path="/repairs/:id" element={<RepairDetailsPage />} />
            <Route path="/repairs/:id/edit" element={<EditRepairPage />} />
            <Route path="/customers" element={<CustomersPage />} />
            <Route path="/customers/:id" element={<CustomerDetailsPage />} />
            <Route path="/records" element={<AllRecordsPage />} />
            <Route path="/settings" element={<SettingsPage />} />

            <Route element={<RoleGuard allowedRoles={["owner", "employee"]} />}>
              <Route path="/payments" element={<PaymentsPage />} />
              <Route path="/reports" element={<ReportsPage />} />
              <Route path="/recycle-bin" element={<RecycleBinPage />} />
            </Route>

            <Route element={<RoleGuard allowedRoles={["owner"]} />}>
              <Route path="/audit-logs" element={<AuditLogsPage />} />
              <Route path="/backups" element={<BackupPage />} />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Suspense>
  );
}
