import React, { useState, useEffect } from 'react';
import api from '../utils/axios';
import { Bell, Heart, MessageCircle, UserPlus, Users, CheckCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';

const Notifications = () => {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchNotifications();
    markAllRead();
  }, []);

  const fetchNotifications = async () => {
    try {
      const res = await api.get('/notifications/');
      setNotifications(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const markAllRead = async () => {
    try {
      await api.post('/notifications/mark-read');
    } catch (err) {}
  };

  const getIcon = (type) => {
    switch (type) {
      case 'like': return <Heart size={20} color="#f91880" />;
      case 'comment': return <MessageCircle size={20} color="var(--accent-primary)" />;
      case 'follow': 
      case 'follow_accept': return <UserPlus size={20} color="#31a24c" />;
      case 'follow_request': return <UserPlus size={20} color="var(--accent-primary)" />;
      case 'group_invite': return <Users size={20} color="#8a2be2" />;
      default: return <Bell size={20} color="var(--text-muted)" />;
    }
  };

  const handleAction = async (e, type, actorId) => {
    e.stopPropagation();
    try {
      await api.post(`/users/${actorId}/${type}`);
      toast.success(type === 'accept' ? 'Connection accepted!' : 'Request declined');
      fetchNotifications();
    } catch (err) {
      toast.error('Failed to process request');
    }
  };

  const handleClick = (notif) => {
    if (notif.type.includes('follow')) navigate(`/profile/${notif.actor_id}`);
    else if (notif.reference_id) {
       navigate(`/`);
    }
  };

  return (
    <div className="animate-fade-in" style={{ padding: '1rem', maxWidth: '600px', margin: '0 auto' }}>
      <div className="flex-between glass" style={{ padding: '1rem 2rem', marginBottom: '2rem' }}>
        <h2><Bell size={24} style={{ marginRight: '8px', verticalAlign: 'middle' }}/> Notifications</h2>
      </div>

      {loading ? (
        <p className="text-center text-muted">Loading...</p>
      ) : notifications.length === 0 ? (
        <div className="glass text-center" style={{ padding: '3rem' }}>
          <CheckCircle size={48} color="var(--accent-light)" style={{ marginBottom: '1rem' }} />
          <h3>All caught up!</h3>
          <p className="text-muted">You have no new notifications.</p>
        </div>
      ) : (
        <div className="glass flex-column" style={{ overflow: 'hidden' }}>
          {notifications.map(n => (
            <div 
              key={n.id} 
              className={`flex-center`} 
              style={{ padding: '1rem', borderBottom: '1px solid var(--border-light)', cursor: 'pointer', backgroundColor: n.is_read ? 'transparent' : 'var(--bg-surface)' }}
              onClick={() => handleClick(n)}
            >
              <div style={{ marginRight: '1rem', padding: '10px', backgroundColor: 'var(--bg-primary)', borderRadius: '50%' }}>
                {getIcon(n.type)}
              </div>
              <div style={{ flex: 1 }}>
                <p><strong>{n.actor?.full_name}</strong> {n.message.replace(n.actor?.full_name, '')}</p>
                <p className="text-muted" style={{ fontSize: '0.8rem' }}>
                  {new Date(n.created_at).toLocaleString()}
                </p>
                
                {n.type === 'follow_request' && (
                  <div className="flex-center gap-md" style={{ marginTop: '0.5rem', justifyContent: 'flex-start' }}>
                    <button className="btn btn-primary" style={{ padding: '4px 12px', fontSize: '0.8rem' }} onClick={(e) => handleAction(e, 'accept', n.actor_id)}>Accept</button>
                    <button className="btn btn-secondary" style={{ padding: '4px 12px', fontSize: '0.8rem' }} onClick={(e) => handleAction(e, 'decline', n.actor_id)}>Decline</button>
                  </div>
                )}
              </div>
              {n.actor?.profile_photo && (
                <img src={n.actor.profile_photo} alt="actor" style={{ width: '40px', height: '40px', borderRadius: '50%', objectFit: 'cover' }} />
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Notifications;
