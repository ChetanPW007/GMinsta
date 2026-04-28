import React, { useState, useEffect } from 'react';
import api from '../utils/axios';
import { useNavigate } from 'react-router-dom';
import { Users, Plus, Search } from 'lucide-react';
import toast from 'react-hot-toast';

const Groups = () => {
  const [myGroups, setMyGroups] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [showCreate, setShowCreate] = useState(false);
  const navigate = useNavigate();

  // Create Group Form
  const [groupName, setGroupName] = useState('');
  const [groupDesc, setGroupDesc] = useState('');
  const [groupCat, setGroupCat] = useState('general');

  useEffect(() => {
    fetchMyGroups();
  }, []);

  const fetchMyGroups = async () => {
    try {
      const res = await api.get('/groups/');
      setMyGroups(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!searchQuery.trim()) return;
    try {
      const res = await api.get(`/groups/search?q=${searchQuery}`);
      setSearchResults(res.data);
    } catch (err) {}
  };

  const handleCreateGroup = async (e) => {
    e.preventDefault();
    try {
      const res = await api.post('/groups/', {
        name: groupName,
        description: groupDesc,
        category: groupCat
      });
      toast.success('Group created!');
      setMyGroups([...myGroups, res.data]);
      setShowCreate(false);
      setGroupName('');
      setGroupDesc('');
    } catch (err) {
      toast.error('Failed to create group');
    }
  };

  const handleJoin = async (groupId) => {
    try {
      await api.post(`/groups/${groupId}/join`);
      toast.success('Joined group!');
      fetchMyGroups(); // Refresh groups
    } catch (err) {
      toast.error('Failed to join');
    }
  };

  return (
    <div className="animate-fade-in" style={{ padding: '1rem', maxWidth: '800px', margin: '0 auto' }}>
      <div className="flex-between glass" style={{ padding: '1rem 2rem', marginBottom: '2rem' }}>
        <div>
          <h2><Users size={24} style={{ marginRight: '8px', verticalAlign: 'middle' }}/> Groups</h2>
          <p className="text-muted">Connect with classes and clubs.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowCreate(!showCreate)}>
          <Plus size={18} /> Create Group
        </button>
      </div>

      {showCreate && (
        <form className="glass animate-slide-up" style={{ padding: '2rem', marginBottom: '2rem' }} onSubmit={handleCreateGroup}>
          <h3>Create a New Group</h3>
          <div className="input-group" style={{ marginTop: '1rem' }}>
            <label className="input-label">Group Name</label>
            <input type="text" className="input-field" value={groupName} onChange={e => setGroupName(e.target.value)} required />
          </div>
          <div className="input-group">
            <label className="input-label">Description</label>
            <textarea className="input-field" value={groupDesc} onChange={e => setGroupDesc(e.target.value)} rows={3} required></textarea>
          </div>
          <div className="input-group">
            <label className="input-label">Category</label>
            <select className="input-field" value={groupCat} onChange={e => setGroupCat(e.target.value)}>
              <option value="class">Class</option>
              <option value="club">Club</option>
              <option value="general">General</option>
            </select>
          </div>
          <button type="submit" className="btn btn-primary">Create</button>
          <button type="button" className="btn btn-secondary" style={{ marginLeft: '1rem' }} onClick={() => setShowCreate(false)}>Cancel</button>
        </form>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(250px, 1fr))', gap: '1rem' }}>
        {myGroups.map(group => (
          <div key={group.id} className="glass" style={{ padding: '1.5rem' }}>
            <div style={{ height: '100px', backgroundColor: 'var(--accent-light)', borderRadius: '8px', marginBottom: '1rem', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
               {/* Placeholder for group photo */}
               <Users size={40} color="var(--accent-primary)" />
            </div>
            <h4>{group.name}</h4>
            <p className="text-muted" style={{ fontSize: '0.85rem', marginBottom: '1rem', height: '40px', overflow: 'hidden' }}>{group.description}</p>
            <div className="flex-between">
              <span className="skill-badge">{group.category}</span>
              <button 
                className="btn btn-secondary" 
                onClick={() => navigate(`/messages/${group.conversation_id}`)}
                style={{ padding: '4px 8px', fontSize: '0.8rem' }}
              >
                Chat
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default Groups;
