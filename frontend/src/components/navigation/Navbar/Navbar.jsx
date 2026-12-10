import { Link } from "react-router-dom";
import { LogIn, Moon, Sun } from "lucide-react";
import logoImg from "../../../assets/images/logo/nanu-logo.webp";
import { useTheme } from "../../../hooks/useTheme";
import { useAuth } from "../../../hooks/useAuth";
import { InstallPrompt } from "../../pwa/InstallPrompt/InstallPrompt";
import { Button } from "../../common/Button/Button";
import "./Navbar.css";

export function Navbar() {
  const { theme, toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  return (
    <header className="nanu-navbar">
      <div className="nanu-navbar__inner">
        <Link to="/" className="nanu-navbar__brand">
          <img src={logoImg} alt="Nanu Mobile Repairing Logo" className="nanu-navbar__logo" />
          <div className="nanu-navbar__brand-text">
            <span className="nanu-navbar__title">Nanu</span>
            <span className="nanu-navbar__sub">Mobile Repairing</span>
          </div>
        </Link>

        <nav className="nanu-navbar__links" aria-label="Public navigation">
          <a href="#services" className="nanu-navbar__link">Services</a>
          <a href="#brands" className="nanu-navbar__link">Brands</a>
          <a href="#about" className="nanu-navbar__link">About</a>
          <a href="#contact" className="nanu-navbar__link">Contact</a>
        </nav>

        <div className="nanu-navbar__actions">
          <InstallPrompt compact />
          <button
            type="button"
            className="nanu-navbar__theme-btn"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            title="Toggle theme"
          >
            {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          <Link to={isAuthenticated ? "/dashboard" : "/login"}>
            <Button variant="dark" size="sm" icon={<LogIn size={15} />}>
              {isAuthenticated ? "Dashboard" : "Staff Login"}
            </Button>
          </Link>
        </div>
      </div>
    </header>
  );
}
