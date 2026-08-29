import { NavLink, Outlet, useNavigate } from 'react-router-dom';

import { useAuth } from '../context/AuthContext';
import { getInitials } from '../utils/formatters';

const navItems = [
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/send-money', label: 'Send Money' },
  { to: '/request-money', label: 'Request Money' },
  { to: '/group-request', label: 'Group Request' },
  { to: '/transactions', label: 'History' },
  { to: '/notifications', label: 'Notifications' },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand-block">
          <div className="brand-mark">M</div>
          <div>
            <p className="brand-name">Money Movement</p>
            <small>Finance workspace</small>
          </div>
        </div>

        <nav className="nav-menu" aria-label="Main navigation">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `nav-item ${isActive ? 'active' : ''}`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="user-card">
          <div className="avatar">{getInitials(user?.name)}</div>
          <div>
            <strong>{user?.name || 'User'}</strong>
            <span>{user?.email || 'No email'}</span>
          </div>
        </div>
      </aside>

      <main className="main-panel">
        <header className="topbar">
          <div>
            <p className="eyebrow">Welcome back</p>
            <h1>{user?.name || 'Money Movement'}</h1>
          </div>

          <button type="button" className="button button-secondary" onClick={handleLogout}>
            Logout
          </button>
        </header>

        <Outlet />
      </main>
    </div>
  );
}
