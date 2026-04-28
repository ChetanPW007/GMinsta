import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Sun, Moon, Bell, Search } from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import { useAuth } from '../../context/AuthContext';
import { useSocket } from '../../context/SocketContext';
import api from '../../utils/axios';
import toast from 'react-hot-toast';
import './layout.css';

const Topbar = () => {
  const { isDarkMode, toggleTheme } = useTheme();
  const { user } = useAuth();
  const { socket } = useSocket();
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    const fetchUnread = async () => {
      try {
        const res = await api.get('/notifications/unread-count');
        setUnreadCount(res.data.count);
      } catch (err) {}
    };
    if (user) {
      fetchUnread();
    }
  }, [user]);

  useEffect(() => {
    if (socket) {
      socket.on('notification_alert', (data) => {
        setUnreadCount(prev => prev + 1);
        toast(data.message, { icon: '🔔' });
      });
      return () => socket.off('notification_alert');
    }
  }, [socket]);

  return (
    <header className="topbar glass-panel flex-between padding-hz animate-fade-in">
      <div className="topbar-left flex-center">
        <Link to="/" className="logo-text flex-center gap-sm" style={{ textDecoration: 'none' }}>
          <img 
            src="/logo.png" 
            alt="GM University Logo" 
            style={{ height: '32px', objectFit: 'contain' }} 
            onError={(e) => { e.target.style.display = 'none'; }}
          />
          <span>GMSphere</span>
        </Link>
      </div>

      <div className="topbar-center">
        <div className="search-bar">
          <Search size={18} className="search-icon" />
          <input type="text" placeholder="Search students, groups..." className="search-input" />
        </div>
      </div>

      <div className="topbar-right flex-center">
        <button onClick={toggleTheme} className="btn-icon" aria-label="Toggle Theme">
          {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
        </button>
        <Link to="/notifications" className="btn-icon notification-btn">
          <Bell size={20} />
          {unreadCount > 0 && <span className="badge">{unreadCount}</span>}
        </Link>
        <Link to="/profile" className="profile-mini-btn">
          {user?.profile_photo ? (
            <img src={user.profile_photo} alt="me" style={{ width: '32px', height: '32px', borderRadius: '50%', objectFit: 'cover' }} />
          ) : (
            <div className="avatar-placeholder">{user?.full_name?.charAt(0) || 'U'}</div>
          )}
        </Link>
      </div>
    </header>
  );
};

export default Topbar;
