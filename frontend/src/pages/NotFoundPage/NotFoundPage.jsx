import { Link } from "react-router-dom";
import { Home } from "lucide-react";
import { MascotIllustration } from "../../components/mascot/MascotIllustration/MascotIllustration";
import { Button } from "../../components/common/Button/Button";
import { useAuth } from "../../hooks/useAuth";
import "./NotFoundPage.css";

export function NotFoundPage() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="nanu-notfound">
      <div className="nanu-notfound__card card">
        <MascotIllustration pose="standing" size="md" alt="Page not found" />
        <span className="nanu-notfound__code">404</span>
        <h1 className="nanu-notfound__title">Page Not Found</h1>
        <p className="nanu-notfound__desc">
          The page you are looking for does not exist or may have been moved.
        </p>
        <Link to={isAuthenticated ? "/dashboard" : "/"}>
          <Button variant="primary" icon={<Home size={16} />}>
            {isAuthenticated ? "Return to Dashboard" : "Return to Home"}
          </Button>
        </Link>
      </div>
    </div>
  );
}
