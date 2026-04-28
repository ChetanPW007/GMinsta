import React, { useEffect, useState } from 'react';
import api from '../utils/axios';
import PostCard from '../components/feed/PostCard';
import CreatePost from '../components/feed/CreatePost';
import './feed.css';

const Feed = () => {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchFeed = async () => {
    setLoading(true);
    try {
      const res = await api.get('/posts/feed');
      setPosts(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchFeed();
  }, []);

  return (
    <div className="feed-container">
      <CreatePost onPostCreated={fetchFeed} />
      
      <div className="feed-posts">
        {loading && <p className="text-center text-muted">Loading feed...</p>}
        
        {!loading && posts.length === 0 && (
          <div className="glass text-center" style={{ padding: '3rem', marginTop: '1rem' }}>
            <h3>Nothing to see here.</h3>
            <p className="text-muted">Follow someone or make a post to get started!</p>
          </div>
        )}

        {posts.map(post => (
          <PostCard key={post.id} post={post} />
        ))}
      </div>
    </div>
  );
};

export default Feed;
