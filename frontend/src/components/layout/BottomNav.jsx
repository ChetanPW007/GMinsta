import React from 'react';
import { NavLink } from 'react-router-dom';
import { Home, MessageSquare, Users, Bell, User } from 'lucide-react';
import './layout.css';

const BottomNav = () => {
  const navItems = [
    { path: '/', icon: <Home size={24} /> },
    { path: '/messages', icon: <MessageSquare size={24} /> },
    { path: '/groups', icon: <Users size={24} /> },
    { path: '/notifications', icon: <Bell size={24} /> },
    { path: '/profile', icon: <User size={24} /> },
  ];

  return (
    <nav className="bottom-nav glass-panel">
      {navItems.map((item) => (
        <NavLink 
          key={item.path} 
          to={item.path} 
          className={({ isActive }) => `bottom-nav-item ${isActive ? 'active' : ''}`}
        >
          {item.icon}
        </NavLink>
      ))}
    </nav>
  );
};

export default BottomNav;
