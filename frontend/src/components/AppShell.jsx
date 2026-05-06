import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import Button from "./ui/Button";
import ThemeToggle from "./ui/ThemeToggle";

const navigationItems = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/projects", label: "Projects" },
  { to: "/tasks", label: "Tasks" },
];

function AppShell() {
  const { user, logout } = useAuth();
  const roleLabel = user?.role === "ADMIN" ? "Admin access" : "Member access";
  const userInitial = user?.name?.trim()?.charAt(0)?.toUpperCase() ?? "U";

  return (
    <div className="app-frame">
      <aside className="app-sidebar">
        <div>
          <div className="sidebar-brand">
            <span className="sidebar-brand-mark">TT</span>
            <div className="sidebar-brand-text">
              <p className="sidebar-brand-label">Team Task Manager</p>
              <h1 className="sidebar-brand-title">Workspace</h1>
            </div>
          </div>
          <nav className="sidebar-nav">
            {navigationItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  isActive ? "sidebar-link sidebar-link-active" : "sidebar-link"
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </div>
        <div className="sidebar-footer">
          <div className="sidebar-user-meta">
            <div className="sidebar-user-header">
              <span className="sidebar-user-avatar" aria-hidden="true">
                {userInitial}
              </span>
              <div className="sidebar-user-copy">
                <p className="sidebar-meta-label">Signed in as</p>
                <p className="sidebar-user-name">{user?.name}</p>
                <p className="sidebar-user-email">{user?.email}</p>
              </div>
            </div>
            <div className="sidebar-user-actions">
              <span
                className={`sidebar-user-role sidebar-user-role-${user?.role?.toLowerCase()}`}
              >
                {user?.role}
              </span>
              <Button
                type="button"
                variant="secondary"
                className="sidebar-logout"
                onClick={logout}
              >
                Log out
              </Button>
            </div>
          </div>
        </div>
      </aside>
      <div className="app-main">
        <header className="app-topbar">
          <div className="topbar-meta">
            <p className="topbar-label">Team Task Manager</p>
            <h2 className="topbar-title">Delivery workspace</h2>
            <p className="topbar-description">
              Manage projects, track tasks, and keep progress visible.
            </p>
          </div>
          <div className="topbar-actions">
            <span className={`topbar-role topbar-role-${user?.role?.toLowerCase()}`}>
              {roleLabel}
            </span>
            <ThemeToggle />
          </div>
        </header>
        <main className="app-content">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export default AppShell;
