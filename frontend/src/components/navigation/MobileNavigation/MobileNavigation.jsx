import { useState } from "react";
import { NavLink } from "react-router-dom";
import {
  IndianRupee,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  PlusCircle,
  Sun,
  Wrench,
  X,
} from "lucide-react";
import logoImg from "../../../assets/images/logo/nanu-logo.webp";
import { useAuth } from "../../../hooks/useAuth";
import { useTheme } from "../../../hooks/useTheme";
import { getNavGroups } from "../Sidebar/Sidebar";
import "./MobileNavigation.css";

export function MobileNavigation() {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const { profile, role, signOut } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const groups = getNavGroups(role);
  const isAuthorized = role === "owner" || role === "employee";

  return (
    <>
      <header className="nanu-mobile-topbar">
        <NavLink to="/dashboard" className="nanu-mobile-topbar__brand">
          <img src={logoImg} alt="Nanu Mobile Repairing" className="nanu-mobile-topbar__logo" />
          <span className="nanu-mobile-topbar__title">Nanu Mobile Repairing</span>
        </NavLink>
        <div className="nanu-mobile-topbar__actions">
          <button
            type="button"
            className="nanu-mobile-icon-btn"
            onClick={toggleTheme}
            aria-label="Toggle theme"
          >
            {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          <button
            type="button"
            className="nanu-mobile-icon-btn"
            onClick={() => setDrawerOpen(true)}
            aria-label="Open navigation menu"
          >
            <Menu size={20} />
          </button>
        </div>
      </header>

      {drawerOpen && (
        <div className="nanu-drawer-backdrop" onClick={() => setDrawerOpen(false)}>
          <div className="nanu-drawer" onClick={(e) => e.stopPropagation()}>
            <div className="nanu-drawer__header">
              <div className="nanu-mobile-topbar__brand">
                <img src={logoImg} alt="Nanu" className="nanu-mobile-topbar__logo" />
                <div>
                  <div className="nanu-mobile-topbar__title">Arpit Gupta</div>
                  <div className="nanu-drawer__role">{profile?.role || "staff"}</div>
                </div>
              </div>
              <button
                type="button"
                className="nanu-mobile-icon-btn"
                onClick={() => setDrawerOpen(false)}
                aria-label="Close navigation menu"
              >
                <X size={20} />
              </button>
            </div>

            <div className="nanu-drawer__body">
              {groups.map((group) => (
                <div key={group.label} className="nanu-drawer__group">
                  <p className="nanu-drawer__group-title">{group.label}</p>
                  {group.items.map((item) => {
                    const Icon = item.icon;
                    return (
                      <NavLink
                        key={item.to}
                        to={item.to}
                        onClick={() => setDrawerOpen(false)}
                        className={({ isActive }) =>
                          `nanu-drawer__link ${isActive ? "is-active" : ""}`
                        }
                      >
                        <Icon size={18} />
                        <span>{item.label}</span>
                      </NavLink>
                    );
                  })}
                </div>
              ))}
            </div>

            <div className="nanu-drawer__footer">
              <button
                type="button"
                className="nanu-drawer__logout"
                onClick={() => {
                  setDrawerOpen(false);
                  signOut();
                }}
              >
                <LogOut size={18} />
                <span>Sign Out</span>
              </button>
            </div>
          </div>
        </div>
      )}

      <nav className="nanu-bottom-nav" aria-label="Mobile quick navigation">
        <NavLink to="/dashboard" className={({ isActive }) => `nanu-bottom-nav__item ${isActive ? "is-active" : ""}`}>
          <LayoutDashboard size={19} />
          <span>Home</span>
        </NavLink>
        <NavLink to="/repairs/active" className={({ isActive }) => `nanu-bottom-nav__item ${isActive ? "is-active" : ""}`}>
          <Wrench size={19} />
          <span>Active</span>
        </NavLink>
        <NavLink to="/repairs/new" className="nanu-bottom-nav__cta" aria-label="New Repair">
          <PlusCircle size={22} />
          <span>New</span>
        </NavLink>
        {isAuthorized ? (
          <NavLink to="/payments" className={({ isActive }) => `nanu-bottom-nav__item ${isActive ? "is-active" : ""}`}>
            <IndianRupee size={19} />
            <span>Payments</span>
          </NavLink>
        ) : (
          <NavLink to="/records" className={({ isActive }) => `nanu-bottom-nav__item ${isActive ? "is-active" : ""}`}>
            <Wrench size={19} />
            <span>Records</span>
          </NavLink>
        )}
        <button type="button" className="nanu-bottom-nav__item" onClick={() => setDrawerOpen(true)}>
          <Menu size={19} />
          <span>More</span>
        </button>
      </nav>
    </>
  );
}
