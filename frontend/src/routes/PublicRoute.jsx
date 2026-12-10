import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import { Loader } from "../components/common/Loader/Loader";

export function PublicRoute({ redirectAuthenticated = false }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading && redirectAuthenticated) {
    return <Loader fullScreen label="Checking session..." />;
  }

  if (redirectAuthenticated && isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return <Outlet />;
}
