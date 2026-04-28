import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { Moon, Sun, Shield, User, LogOut, Camera } from 'lucide-react';
import api from '../utils/axios';
import toast from 'react-hot-toast';

const Settings = () => {
  const { user, logout } = useAuth();
  const { isDarkMode, toggleTheme } = useTheme();
  const [uploading, setUploading] = useState(false);

  const handlePhotoUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    try {
      await api.post('/users/me/photo', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      toast.success('Profile photo updated! Refresh to see changes.');
    } catch (err) {
      toast.error('Failed to upload photo');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="animate-fade-in" style={{ padding: '1rem', maxWidth: '600px', margin: '0 auto' }}>
      <h2 style={{ marginBottom: '2rem' }}>Settings</h2>

      <div className="glass" style={{ padding: '2rem', marginBottom: '1.5rem' }}>
        <h3 className="flex-center" style={{ justifyContent: 'flex-start', gap: '8px', marginBottom: '1rem' }}>
          <User size={20}/> Profile Settings
        </h3>
        <p className="text-muted" style={{ marginBottom: '1.5rem' }}>Update your account details and profile photo.</p>
        
        <div className="flex-center" style={{ justifyContent: 'flex-start', gap: '1rem', marginBottom: '2rem' }}>
          <img src={user?.profile_photo || 'https://via.placeholder.com/80'} alt="avatar" style={{ width: '80px', height: '80px', borderRadius: '50%', objectFit: 'cover' }} />
          <div>
            <input type="file" id="photo-upload" hidden accept="image/*" onChange={handlePhotoUpload} />
            <button className="btn btn-secondary" onClick={() => document.getElementById('photo-upload').click()} disabled={uploading}>
              <Camera size={16}/> {uploading ? 'Uploading...' : 'Change Photo'}
            </button>
          </div>
        </div>
      </div>

      <div className="glass" style={{ padding: '2rem', marginBottom: '1.5rem' }}>
        <h3 className="flex-center" style={{ justifyContent: 'flex-start', gap: '8px', marginBottom: '1rem' }}>
          {isDarkMode ? <Moon size={20}/> : <Sun size={20}/>} Appearance
        </h3>
        <div className="flex-between">
          <p>Dark Mode</p>
          <button className={`btn ${isDarkMode ? 'btn-primary' : 'btn-secondary'}`} onClick={toggleTheme}>
            {isDarkMode ? 'Enabled' : 'Disabled'}
          </button>
        </div>
      </div>

      <div className="glass" style={{ padding: '2rem', marginBottom: '2rem' }}>
        <h3 className="flex-center" style={{ justifyContent: 'flex-start', gap: '8px', marginBottom: '1rem', color: '#e41e3f' }}>
          <Shield size={20} /> Danger Zone
        </h3>
        <p className="text-muted" style={{ marginBottom: '1rem' }}>Log out from this device.</p>
        <button className="btn btn-secondary" style={{ color: '#e41e3f', borderColor: '#e41e3f' }} onClick={() => { logout(); window.location.href = '/login'; }}>
          <LogOut size={16} /> Log Out
        </button>
      </div>
    </div>
  );
};

export default Settings;
