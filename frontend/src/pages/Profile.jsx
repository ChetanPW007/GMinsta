import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../utils/axios';
import { User, MapPin, Calendar, BookOpen, Edit2, UserPlus, UserCheck } from 'lucide-react';
import PostCard from '../components/feed/PostCard';
import toast from 'react-hot-toast';
import './profile.css';

const Profile = () => {
  const { id } = useParams();
  const { user: currentUser } = useAuth();
  
  const [profileData, setProfileData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isFollowing, setIsFollowing] = useState(false);
  const [isRequested, setIsRequested] = useState(false);
  const [isEditing, setIsEditing] = useState(false);
  const [posts, setPosts] = useState([]);
  const [editForm, setEditForm] = useState({
    bio: '',
    department: '',
    year: 1,
    skills: ''
  });

  const isOwnProfile = !id || id === currentUser?.id;
  const targetId = isOwnProfile ? currentUser?.id : id;

  useEffect(() => {
    const fetchProfile = async () => {
      setLoading(true);
      try {
        const res = await api.get(`/users/${targetId}`);
        setProfileData(res.data);
        setIsFollowing(res.data.followers?.includes(currentUser?.id));
        setIsRequested(res.data.pending_requests?.includes(currentUser?.id));
        if (isOwnProfile) {
          setEditForm({
            bio: res.data.bio || '',
            department: res.data.department || '',
            year: res.data.year || 1,
            skills: res.data.skills?.join(', ') || ''
          });
        }
      } catch (err) {
        console.error(err);
        toast.error('Failed to load profile');
      } finally {
        setLoading(false);
      }
    };
    const fetchUserPosts = async () => {
      try {
        const res = await api.get(`/posts/user/${targetId}`);
        setPosts(res.data);
      } catch (err) {}
    };

    if (targetId) {
      fetchProfile();
      fetchUserPosts();
    }
  }, [targetId, currentUser, isOwnProfile]);

  const handleUpdate = async (e) => {
    e.preventDefault();
    try {
      const data = {
        ...editForm,
        skills: editForm.skills.split(',').map(s => s.trim()).filter(s => s)
      };
      const res = await api.patch('/users/me', data);
      setProfileData(res.data);
      setIsEditing(false);
      toast.success('Profile updated!');
    } catch (err) {
      toast.error('Update failed');
    }
  };

  const handlePhotoUpload = async (e, type) => {
    const file = e.target.files[0];
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    try {
      const endpoint = type === 'profile' ? '/users/me/photo' : '/users/me/cover';
      const res = await api.post(endpoint, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setProfileData(prev => ({...prev, ...res.data}));
      toast.success(`${type === 'profile' ? 'Profile' : 'Cover'} photo updated!`);
    } catch (err) {
      toast.error('Upload failed');
    }
  };

  const handleFollow = async () => {
    try {
      const res = await api.post(`/users/${targetId}/request`);
      if (res.data.status === 'requested') {
        setIsRequested(true);
        toast.success('Connection request sent!');
      } else if (res.data.status === 'disconnected') {
        setIsFollowing(false);
        setIsRequested(false);
        toast.success('Disconnected');
      } else if (res.data.status === 'already_requested') {
        toast.error('Request already sent');
      }
    } catch (err) {
      toast.error('Action failed');
    }
  };

  if (loading) return <div className="flex-center" style={{ height: '50vh' }}>Loading profile...</div>;
  if (!profileData) return <div className="flex-center" style={{ height: '50vh' }}>Profile not found</div>;

  return (
    <div className="profile-container animate-fade-in">
      <div className="profile-header glass">
        <div className="cover-photo" style={{ backgroundImage: `url(${profileData.cover_photo || 'https://via.placeholder.com/800x200?text=Cover'})` }}></div>
        
        <div className="profile-info-section">
          <div className="profile-avatar-container">
            <img src={profileData.profile_photo || 'https://via.placeholder.com/150'} alt="Profile" className="profile-avatar" />
          </div>
          
          <div className="profile-details">
            <div className="profile-name-row flex-between">
              <div>
                <h2>{profileData.full_name}</h2>
                <p className="text-muted">@{profileData.usn}</p>
              </div>
              
              <div className="profile-actions">
                {isOwnProfile ? (
                  <button className="btn btn-secondary" onClick={() => setIsEditing(true)}>
                    <Edit2 size={16} /> Edit Profile
                  </button>
                ) : (
                  <button 
                    className={`btn ${isFollowing || isRequested ? 'btn-secondary' : 'btn-primary'}`} 
                    onClick={handleFollow}
                    disabled={isRequested && !isFollowing}
                  >
                    {isFollowing ? <><UserCheck size={16}/> Connected</> : 
                     isRequested ? <><Calendar size={16}/> Requested</> : 
                     <><UserPlus size={16}/> Connect</>}
                  </button>
                )}
              </div>
            </div>
            
            <p className="profile-bio">{profileData.bio || "No bio yet."}</p>
            
            <div className="profile-meta">
              <span className="meta-item"><BookOpen size={16}/> {profileData.department}</span>
              <span className="meta-item"><Calendar size={16}/> Year {profileData.year}</span>
            </div>

            {profileData.skills && profileData.skills.length > 0 && (
              <div className="profile-skills">
                {profileData.skills.map((skill, i) => (
                  <span key={i} className="skill-badge">{skill}</span>
                ))}
              </div>
            )}
            
            <div className="profile-stats">
              <span><strong>{profileData.followers?.length || 0}</strong> Followers</span>
              <span><strong>{profileData.following?.length || 0}</strong> Following</span>
            </div>
          </div>
        </div>
      </div>

      <div className="profile-tabs glass">
        <button className="tab active">Posts</button>
        <button className="tab">About</button>
        <button className="tab">Connections</button>
      </div>

      <div className="profile-content">
        {posts.length > 0 ? (
          <div className="posts-list flex-column gap-md" style={{ marginTop: '1rem' }}>
            {posts.map(post => (
              <PostCard key={post.id} post={post} />
            ))}
          </div>
        ) : (
          <div className="glass padding-hz" style={{ padding: '2rem', textAlign: 'center', marginTop: '1rem' }}>
            <p className="text-muted">No posts yet.</p>
          </div>
        )}
      </div>

      {isEditing && (
        <div className="modal-overlay flex-center">
          <div className="modal-content glass animate-slide-up" style={{ width: '100%', maxWidth: '500px', padding: '2rem' }}>
            <h3>Edit Profile</h3>
            
            <div className="flex-center gap-md" style={{ marginTop: '1.5rem', marginBottom: '1rem' }}>
              <div className="input-group" style={{ flex: 1 }}>
                <label className="input-label">Update Profile Photo</label>
                <input type="file" accept="image/*" className="input-field" onChange={(e) => handlePhotoUpload(e, 'profile')} />
              </div>
              <div className="input-group" style={{ flex: 1 }}>
                <label className="input-label">Update Banner Photo</label>
                <input type="file" accept="image/*" className="input-field" onChange={(e) => handlePhotoUpload(e, 'cover')} />
              </div>
            </div>

            <form onSubmit={handleUpdate} className="flex-column gap-md">
              <div className="input-group">
                <label className="input-label">Bio</label>
                <textarea 
                  className="input-field" 
                  value={editForm.bio} 
                  onChange={e => setEditForm({...editForm, bio: e.target.value})}
                  rows="3"
                />
              </div>
              <div className="flex-center gap-md">
                <div className="input-group" style={{ flex: 1 }}>
                  <label className="input-label">Department</label>
                  <input 
                    type="text" className="input-field" 
                    value={editForm.department} 
                    onChange={e => setEditForm({...editForm, department: e.target.value})}
                  />
                </div>
                <div className="input-group" style={{ width: '80px' }}>
                  <label className="input-label">Year</label>
                  <input 
                    type="number" className="input-field" min="1" max="4"
                    value={editForm.year} 
                    onChange={e => setEditForm({...editForm, year: parseInt(e.target.value)})}
                  />
                </div>
              </div>
              <div className="input-group">
                <label className="input-label">Skills (comma separated)</label>
                <input 
                  type="text" className="input-field" 
                  value={editForm.skills} 
                  onChange={e => setEditForm({...editForm, skills: e.target.value})}
                  placeholder="e.g. React, Python, UI Design"
                />
              </div>
              <div className="flex-center gap-md" style={{ marginTop: '1rem' }}>
                <button type="button" className="btn btn-secondary" style={{ flex: 1 }} onClick={() => setIsEditing(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Profile;
