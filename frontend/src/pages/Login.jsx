import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import './auth.css';

const Login = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    const success = await login(email, password);
    setLoading(false);
    if (success) {
      navigate('/');
    }
  };

  return (
    <div className="auth-container flex-center">
      <div className="auth-card glass animate-slide-up">
        <div className="flex-center" style={{ marginBottom: '1rem', gap: '10px' }}>
          <img 
            src="/logo.png" 
            alt="GM University Logo" 
            style={{ height: '40px', objectFit: 'contain' }} 
            onError={(e) => { e.target.style.display = 'none'; }}
          />
          <h1 className="logo-text text-center" style={{ margin: 0 }}>GMSphere</h1>
        </div>
        <h2 className="text-center" style={{ marginBottom: '2rem' }}>Welcome Back</h2>
        
        <form onSubmit={handleSubmit} className="flex-column gap-md">
          <div className="input-group">
            <label className="input-label">Email Address (University or Gmail)</label>
            <input 
              type="email" 
              className="input-field" 
              value={email} 
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@gmu.edu or gmail.com"
              required 
            />
          </div>
          
          <div className="input-group">
            <label className="input-label">Password</label>
            <input 
              type="password" 
              className="input-field" 
              value={password} 
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required 
            />
          </div>
          
          <button type="submit" className="btn btn-primary" disabled={loading} style={{ marginTop: '0.5rem' }}>
            {loading ? 'Logging in...' : 'Sign In'}
          </button>

          <div className="divider">
            <span>OR</span>
          </div>

          <button 
            type="button" 
            className="btn btn-secondary flex-center gap-sm"
            onClick={() => toast.success("Google Login coming soon! For now, please use the form with your Gmail address.")}
            style={{ backgroundColor: 'white', color: '#333', border: '1px solid #ddd' }}
          >
            <img src="https://www.google.com/favicon.ico" alt="G" style={{ width: '16px' }} />
            Continue with Google
          </button>
        </form>
        
        <p className="text-center" style={{ marginTop: '1.5rem', fontSize: '0.9rem' }}>
          Don't have an account? <Link to="/register">Sign up</Link>
        </p>
      </div>
    </div>
  );
};

export default Login;
