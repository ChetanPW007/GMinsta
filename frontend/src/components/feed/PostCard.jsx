import React, { useState } from 'react';
import { useAuth } from '../../context/AuthContext';
import { Link } from 'react-router-dom';
import { Heart, MessageCircle, Share2, MoreHorizontal } from 'lucide-react';
import api from '../../utils/axios';
import toast from 'react-hot-toast';


const PostCard = ({ post, onLikeToggle }) => {
  const { user } = useAuth();
  const [isLiked, setIsLiked] = useState(post.likes?.includes(user?.id));
  const [likesCount, setLikesCount] = useState(post.likes?.length || 0);
  const [showComments, setShowComments] = useState(false);
  const [commentText, setCommentText] = useState('');
  const [comments, setComments] = useState(post.comments || []);

  const handleLike = async () => {
    try {
      setIsLiked(!isLiked);
      setLikesCount(prev => isLiked ? prev - 1 : prev + 1);
      await api.post(`/posts/${post.id}/like`);
      if (onLikeToggle) onLikeToggle(post.id);
    } catch (err) {
      setIsLiked(isLiked); // revert
      setLikesCount(prev => isLiked ? prev + 1 : prev - 1);
    }
  };

  const submitComment = async (e) => {
    e.preventDefault();
    if (!commentText.trim()) return;
    try {
      const res = await api.post(`/posts/${post.id}/comment`, { text: commentText });
      setComments([...comments, res.data]);
      setCommentText('');
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="post-card glass animate-slide-up">
      <div className="post-header flex-between">
        <div className="post-author flex-center" style={{ gap: '12px' }}>
          <img src={post.author?.profile_photo || 'https://via.placeholder.com/40'} alt="author" className="post-avatar" />
          <div>
            <Link to={`/profile/${post.author?.id}`} className="author-name">
              <strong>{post.author?.full_name}</strong>
            </Link>
            <p className="post-time text-muted">
              {new Date(post.created_at).toLocaleDateString()}
            </p>
          </div>
        </div>
        <button className="btn-icon"><MoreHorizontal size={20} /></button>
      </div>

      <div className="post-body">
        <p className="post-content">{post.content}</p>
        
        {post.media && post.media.length > 0 && (
          <div className="post-media-grid">
            {post.media.map((m, i) => (
              m.type === 'image' 
                ? <img key={i} src={m.url} alt="Post media" className="post-media-item" />
                : <video key={i} src={m.url} controls className="post-media-item" />
            ))}
          </div>
        )}
      </div>

      <div className="post-actions flex-between">
        <button className={`action-btn ${isLiked ? 'liked' : ''}`} onClick={handleLike}>
          <Heart size={20} fill={isLiked ? 'currentColor' : 'none'} /> 
          <span>{likesCount}</span>
        </button>
        <button className="action-btn" onClick={() => setShowComments(!showComments)}>
          <MessageCircle size={20} /> 
          <span>{comments.length}</span>
        </button>
        <button className="action-btn" onClick={() => {
          navigator.clipboard.writeText(`${window.location.origin}/profile/${post.author?.id}`);
          toast.success('Profile link copied to clipboard!');
        }}>
          <Share2 size={20} />
        </button>
      </div>

      {showComments && (
        <div className="post-comments-section animate-fade-in">
          <form onSubmit={submitComment} className="comment-input-area flex-center gap-md">
            <img src={user?.profile_photo || 'https://via.placeholder.com/32'} className="comment-avatar" alt="me"/>
            <input 
              type="text" 
              placeholder="Write a comment..." 
              className="input-field comment-input"
              value={commentText}
              onChange={(e) => setCommentText(e.target.value)}
            />
            <button type="submit" className="btn btn-primary" style={{ padding: '8px 12px' }}>Send</button>
          </form>

          <div className="comments-list">
            {comments.map((c, i) => (
              <div key={i} className="comment-item">
                <img src={c.profile_photo || 'https://via.placeholder.com/32'} className="comment-avatar" alt="user"/>
                <div className="comment-bubble">
                  <strong>{c.full_name}</strong>
                  <p>{c.text}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default PostCard;
