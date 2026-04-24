import { NavLink } from "react-router-dom";

import { useAuth } from "./AuthProvider";

const navItems = [
  { to: "/", label: "Dashboard", roles: ["admin", "analyst", "manager"] },
  { to: "/datasets/upload", label: "Upload Dataset", roles: ["admin", "analyst"] },
  { to: "/reports", label: "Reports Archive", roles: ["admin", "analyst", "manager"] },
  { to: "/admin", label: "Admin", roles: ["admin"] }
];

export function Sidebar() {
  const { user, logout } = useAuth();

  return (
    <aside className="sidebar">
      <div>
        <p className="eyebrow">University Analytics MVP</p>
        <h1>Decision cockpit</h1>
        <p className="muted">Import, validate, analyze and prepare management reports.</p>
      </div>

      <nav className="sidebar-nav">
        {navItems
          .filter((item) => (user?.role ? item.roles.includes(user.role) : false))
          .map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
            >
              {item.label}
            </NavLink>
          ))}
      </nav>

      <div className="sidebar-footer">
        <div className="user-badge">
          <strong>{user?.email}</strong>
          <span>{user?.role}</span>
        </div>
        <button className="ghost-button" onClick={logout} type="button">
          Sign out
        </button>
      </div>
    </aside>
  );
}
