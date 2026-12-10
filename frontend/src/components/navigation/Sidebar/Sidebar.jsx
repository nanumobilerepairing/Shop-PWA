import { NavLink } from "react-router-dom";
import {
  ArchiveRestore,
  BarChart3,
  ChevronLeft,
  ChevronRight,
  ClipboardList,
  DatabaseBackup,
  FileClock,
  IndianRupee,
  LayoutDashboard,
  LogOut,
  Moon,
  PlusCircle,
  Settings,
  Sun,
  Users,
  Wrench,
} from "lucide-react";
import logoImg from "../../../assets/images/logo/nanu-logo.webp";
import { useAuth } from "../../../hooks/useAuth";
import { useTheme } from "../../../hooks/useTheme";
import "./Sidebar.css";

export function getNavGroups(role) {
  const isOwner = role === "owner";
  const isAuthorized = role === "owner" || role === "employee";

  return [
    {
      label: "Operations",
      items: [
        { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
        { to: "/repairs/new", label: "New Repair", icon: PlusCircle },
        { to: "/repairs/active", label: "Active Services", icon: Wrench },
        { to: "/records", label: "All Records", icon: ClipboardList },
      ],
    },
    {
      label: "Customers & Finance",
      items: [
        { to: "/customers", label: "Customers", icon: Users },
        ...(isAuthorized ? [{ to: "/payments", label: "Payments", icon: IndianRupee }] : []),
        ...(isAuthorized ? [{ to: "/reports", label: "Reports", icon: BarChart3 }] : []),
      ],
    },
    {
      label: "Administration",
      items: [
        ...(isAuthorized ? [{ to: "/recycle-bin", label: "Recycle Bin", icon: ArchiveRestore }] : []),
        ...(isOwner ? [{ to: "/audit-logs", label: "Audit Logs", icon: FileClock }] : []),
        ...(isOwner ? [{ to: "/backups", label: "Backups", icon: DatabaseBackup }] : []),
        { to: "/settings", label: "Settings", icon: Settings },
      ],
    },
  ];
}

export function Sidebar({ collapsed, onToggleCollapse }) {
  const { profile, role, signOut } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const groups = getNavGroups(role);

  return (
    <aside className={`nanu-sidebar ${collapsed ? "is-collapsed" : ""}`}>
      <div className="nanu-sidebar__header">
        <NavLink to="/dashboard" className="nanu-sidebar__brand">
          <img src={logoImg} alt="Nanu Mobile Repairing" className="nanu-sidebar__logo" />
          {!collapsed && (
            <div className="nanu-sidebar__brand-text">
              <span className="nanu-sidebar__title">Nanu</span>
              <span className="nanu-sidebar__sub">Mobile Repairing</span>
            </div>
          )}
        </NavLink>
        <button
          type="button"
          className="nanu-sidebar__collapse-btn"
          onClick={onToggleCollapse}
          aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
        >
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      <nav className="nanu-sidebar__nav" aria-label="Main navigation">
        {groups.map((group) => (
          <div key={group.label} className="nanu-sidebar__group">
            {!collapsed && <p className="nanu-sidebar__group-label">{group.label}</p>}
            <ul className="nanu-sidebar__list">
              {group.items.map((item) => {
                const Icon = item.icon;
                return (
                  <li key={item.to}>
                    <NavLink
                      to={item.to}
                      className={({ isActive }) =>
                        `nanu-sidebar__item ${isActive ? "is-active" : ""}`
                      }
                      title={collapsed ? item.label : undefined}
                    >
                      <Icon size={19} className="nanu-sidebar__item-icon" />
                      {!collapsed && <span>{item.label}</span>}
                    </NavLink>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>

      <div className="nanu-sidebar__footer">
        {!collapsed && profile && (
          <div className="nanu-sidebar__user">
            <div className="nanu-sidebar__avatar">A</div>
            <div className="nanu-sidebar__user-meta">
              <span className="nanu-sidebar__user-name">Arpit Gupta</span>
              <span className="nanu-sidebar__user-role">{profile.role}</span>
            </div>
          </div>
        )}
        <div className="nanu-sidebar__footer-actions">
          <button
            type="button"
            className="nanu-sidebar__action-btn"
            onClick={toggleTheme}
            title="Toggle light/dark theme"
            aria-label="Toggle theme"
          >
            {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
            {!collapsed && <span>{theme === "dark" ? "Light" : "Dark"}</span>}
          </button>
          <button
            type="button"
            className="nanu-sidebar__action-btn nanu-sidebar__action-btn--danger"
            onClick={signOut}
            title="Sign out"
            aria-label="Sign out"
          >
            <LogOut size={18} />
            {!collapsed && <span>Logout</span>}
          </button>
        </div>
      </div>
    </aside>
  );
}
