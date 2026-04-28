import React from 'react';
import { NavLink } from 'react-router-dom';
import { Home, MessageSquare, Users, User, Settings } from 'lucide-react';
import './layout.css';

const Sidebar = () => {
  const navItems = [
    { path: '/', icon: <Home size={24} />, label: 'Home' },
    { path: '/messages', icon: <MessageSquare size={24} />, label: 'Messages' },
    { path: '/groups', icon: <Users size={24} />, label: 'Groups' },
    { path: '/profile', icon: <User size={24} />, label: 'Profile' },
    { path: '/settings', icon: <Settings size={24} />, label: 'Settings' },
  ];

  return (
    <aside className="sidebar glass-panel flex-column animate-slide-up">
      <nav className="nav-menu">
        {navItems.map((item) => (
          <NavLink 
            key={item.path} 
            to={item.path} 
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </NavLink>
        ))}
      </nav>
      
      <div className="sidebar-footer">
        <button className="btn btn-secondary" style={{ width: '100%', justifyContent: 'flex-start' }}>
          Logout
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
