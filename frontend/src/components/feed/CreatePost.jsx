import React, { useState, useRef } from 'react';
import { Image, Video, Send } from 'lucide-react';
import api from '../../utils/axios';
import toast from 'react-hot-toast';
import { useAuth } from '../../context/AuthContext';

const CreatePost = ({ onPostCreated }) => {
  const { user } = useAuth();
  const [content, setContent] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const fileInputRef = useRef(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!content.trim() && !selectedFile) return;

    setIsSubmitting(true);
    try {
      // 1. Create text post
      const res = await api.post(`/posts/?content=${encodeURIComponent(content)}&visibility=public`);
      const newPost = res.data;

      // 2. Upload media if any
      if (selectedFile) {
        const formData = new FormData();
        formData.append('file', selectedFile);
        await api.post(`/posts/${newPost.id}/media`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
      }

      toast.success("Post created!");
      setContent('');
      setSelectedFile(null);
      if (onPostCreated) onPostCreated(); // trigger feed refresh
    } catch (err) {
      toast.error('Failed to create post');
      console.error(err);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="create-post-card glass">
      <div className="create-post-top">
        <img src={user?.profile_photo || 'https://via.placeholder.com/48'} alt="avatar" className="cp-avatar" />
        <textarea 
          placeholder="What's happening on campus?"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          className="cp-input"
          rows="2"
        />
      </div>
      
      {selectedFile && (
        <div className="cp-preview animate-fade-in">
          <span>{selectedFile.name} attached</span>
          <button onClick={() => setSelectedFile(null)} className="btn-icon">×</button>
        </div>
      )}

      <div className="create-post-bottom flex-between">
        <div className="cp-actions">
          <input 
            type="file" 
            ref={fileInputRef} 
            hidden 
            accept="image/*,video/*"
            onChange={(e) => setSelectedFile(e.target.files[0])}
          />
          <button className="btn-icon" style={{ color: '#45bd62' }} onClick={() => fileInputRef.current.click()}>
            <Image size={24} />
          </button>
          <button className="btn-icon" style={{ color: '#f42271' }}>
            <Video size={24} />
          </button>
        </div>
        <button 
          className="btn btn-primary" 
          onClick={handleSubmit}
          disabled={isSubmitting || (!content.trim() && !selectedFile)}
        >
          {isSubmitting ? 'Posting...' : <><Send size={16}/> Post</>}
        </button>
      </div>
    </div>
  );
};

export default CreatePost;
