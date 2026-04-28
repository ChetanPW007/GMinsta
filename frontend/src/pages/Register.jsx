import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './auth.css';

const Register = () => {
  const [formData, setFormData] = useState({
    email: '',
    full_name: '',
    usn: '',
    password: '',
    department: '',
    year: 1
  });
  const [loading, setLoading] = useState(false);
  
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: name === 'year' ? parseInt(value) : value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    const success = await register(formData);
    setLoading(false);
    if (success) {
      navigate('/');
    }
  };

  return (
    <div className="auth-container flex-center" style={{ minHeight: '100vh', padding: '2rem' }}>
      <div className="auth-card glass animate-slide-up" style={{ width: '100%', maxWidth: '500px' }}>
        <div className="flex-center" style={{ marginBottom: '1rem', gap: '10px' }}>
          <img 
            src="/logo.png" 
            alt="GM University Logo" 
            style={{ height: '40px', objectFit: 'contain' }} 
            onError={(e) => { e.target.style.display = 'none'; }}
          />
          <h1 className="logo-text text-center" style={{ margin: 0 }}>GMSphere</h1>
        </div>
        <h2 className="text-center" style={{ marginBottom: '1.5rem' }}>Create Account</h2>
        
        <form onSubmit={handleSubmit} className="flex-column gap-md">
          <div className="input-group">
            <label className="input-label">Email Address (University or Gmail)</label>
            <input 
              type="email" name="email" className="input-field" 
              value={formData.email} onChange={handleChange} 
              placeholder="name@gmu.edu or gmail.com"
              required 
            />
          </div>
          
          <div className="input-group">
            <label className="input-label">Full Name</label>
            <input 
              type="text" name="full_name" className="input-field" 
              value={formData.full_name} onChange={handleChange} required 
            />
          </div>

          <div className="input-group">
            <label className="input-label">USN (University Serial Number)</label>
            <input 
              type="text" name="usn" className="input-field" 
              value={formData.usn} onChange={handleChange} 
              placeholder="e.g. 1GM21CS001"
              required 
            />
          </div>
          
          <div className="input-group">
            <label className="input-label">Password</label>
            <input 
              type="password" name="password" className="input-field" 
              value={formData.password} onChange={handleChange} required minLength="6"
            />
          </div>

          <div style={{ display: 'flex', gap: '1rem' }}>
            <div className="input-group" style={{ flex: 2 }}>
              <label className="input-label">Department</label>
              <input 
                type="text" name="department" className="input-field" 
                value={formData.department} onChange={handleChange} required 
              />
            </div>
            <div className="input-group" style={{ flex: 1 }}>
              <label className="input-label">Year (1-4)</label>
              <input 
                type="number" name="year" min="1" max="4" className="input-field" 
                value={formData.year} onChange={handleChange} required 
              />
            </div>
          </div>
          
          <button type="submit" className="btn btn-primary" disabled={loading} style={{ marginTop: '1rem' }}>
            {loading ? 'Creating...' : 'Sign Up'}
          </button>
        </form>
        
        <p className="text-center" style={{ marginTop: '1.5rem', fontSize: '0.9rem' }}>
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
};

export default Register;
