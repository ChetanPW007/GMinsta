import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../utils/axios';
import { useSocket } from '../context/SocketContext';
import { useAuth } from '../context/AuthContext';
import { Send, Image as ImageIcon, Mic } from 'lucide-react';
import './chat.css';

const Chat = () => {
  const { id: activeConvId } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const { socket, onlineUsers } = useSocket();

  const [conversations, setConversations] = useState([]);
  const [messages, setMessages] = useState([]);
  const [messageText, setMessageText] = useState('');
  const [loadingConv, setLoadingConv] = useState(true);
  
  const messagesEndRef = useRef(null);

  useEffect(() => {
    fetchConversations();
  }, []);

  useEffect(() => {
    if (activeConvId) {
      fetchMessages(activeConvId);
      markSeen(activeConvId);
    }
  }, [activeConvId]);

  useEffect(() => {
    if (socket) {
      socket.on('new_message_alert', (msg) => {
        if (msg.conversation_id === activeConvId) {
          setMessages(prev => [...prev, msg]);
          markSeen(activeConvId);
        }
        fetchConversations(); // Update list to capture latest message summary
      });
      return () => {
        socket.off('new_message_alert');
      };
    }
  }, [socket, activeConvId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const fetchConversations = async () => {
    try {
      const res = await api.get('/messages/conversations');
      setConversations(res.data);
      if (!activeConvId && res.data.length > 0) {
        navigate(`/messages/${res.data[0].id}`);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchMessages = async (convId) => {
    setLoadingConv(true);
    try {
      const res = await api.get(`/messages/conversations/${convId}/messages`);
      setMessages(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoadingConv(false);
    }
  };

  const markSeen = async (convId) => {
    try {
      await api.post(`/messages/conversations/${convId}/seen`);
    } catch (err) {}
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!messageText.trim() || !activeConvId) return;

    try {
      const res = await api.post(`/messages/conversations/${activeConvId}/messages`, {
        type: 'text',
        content: messageText
      });
      setMessages(prev => [...prev, res.data]);
      setMessageText('');
      
      // Optionally emit to socket directly if backend relies on it
      // if (socket) socket.emit('new_message', res.data);
      
      fetchConversations();
    } catch (err) {
      console.error(err);
    }
  };

  const handleFileUpload = async (e, type) => {
    const file = e.target.files[0];
    if (!file || !activeConvId) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await api.post(`/messages/conversations/${activeConvId}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setMessages(prev => [...prev, res.data]);
      fetchConversations();
    } catch (err) {
      console.error(err);
    }
  };

  // Helper to determine display name and photo for a conversation
  const getConvDetails = (conv) => {
    if (conv.type === 'direct') {
      return {
        name: conv.other_user?.full_name || 'Unknown',
        photo: conv.other_user?.profile_photo || 'https://via.placeholder.com/40',
        online: onlineUsers.has(conv.other_user?.id) || conv.other_user?.is_online,
      };
    }
    return {
      name: conv.group_name || 'Group',
      photo: conv.group_photo || 'https://via.placeholder.com/40?text=Grp',
      online: false
    };
  };

  const activeConv = conversations.find(c => c.id === activeConvId);
  const activeConvDetails = activeConv ? getConvDetails(activeConv) : null;

  return (
    <div className="chat-container glass">
      <div className="chat-sidebar">
        <div className="chat-sidebar-header">
          <h3>Messages</h3>
        </div>
        <div className="conv-list">
          {conversations.map(conv => {
            const details = getConvDetails(conv);
            return (
              <div 
                key={conv.id} 
                className={`conv-item flex-center ${conv.id === activeConvId ? 'active' : ''}`}
                onClick={() => navigate(`/messages/${conv.id}`)}
              >
                <div style={{ position: 'relative' }}>
                  <img src={details.photo} alt="user" className="conv-avatar" />
                  {details.online && <div className="online-indicator"></div>}
                </div>
                <div className="conv-summary">
                  <strong>{details.name}</strong>
                  <p className="last-message text-muted text-truncate">
                    {conv.last_message?.text || 'No messages yet'}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="chat-main">
        {activeConvDetails ? (
          <>
            <div className="chat-header flex-between glass-panel">
              <div className="flex-center gap-md">
                <img src={activeConvDetails.photo} alt="user" className="conv-avatar" />
                <div>
                  <strong>{activeConvDetails.name}</strong>
                  {activeConvDetails.online && <p className="text-muted" style={{fontSize: '0.8rem'}}>Online</p>}
                </div>
              </div>
            </div>

            <div className="chat-messages padding-hz">
              {loadingConv ? (
                <div className="flex-center" style={{ height: '100%' }}>Loading...</div>
              ) : (
                messages.map((m, i) => {
                  const isMe = m.sender_id === user.id;
                  return (
                    <div key={m.id || i} className={`message-wrapper ${isMe ? 'me' : 'them'}`}>
                      <div className="message-bubble">
                        {m.type === 'text' && <p>{m.content}</p>}
                        {m.type === 'image' && <img src={m.content} alt="sent" style={{ maxWidth: '100%', borderRadius: '8px' }} />}
                        {m.type === 'audio' && <audio src={m.content} controls />}
                      </div>
                    </div>
                  );
                })
              )}
              <div ref={messagesEndRef} />
            </div>

            <form className="chat-input-area glass-panel flex-center gap-md" onSubmit={sendMessage}>
              <button type="button" className="action-btn" onClick={() => document.getElementById('chat-img').click()}>
                <ImageIcon size={20} />
              </button>
              <input type="file" id="chat-img" accept="image/*" hidden onChange={(e) => handleFileUpload(e, 'image')} />
              
              <button type="button" className="action-btn" onClick={() => document.getElementById('chat-aud').click()}>
                <Mic size={20} />
              </button>
              <input type="file" id="chat-aud" accept="audio/*" hidden onChange={(e) => handleFileUpload(e, 'audio')} />
              
              <input 
                type="text" 
                className="input-field message-input" 
                placeholder="Type a message..." 
                value={messageText}
                onChange={e => setMessageText(e.target.value)}
              />
              
              <button type="submit" className="btn btn-primary" disabled={!messageText.trim()}>
                <Send size={18} />
              </button>
            </form>
          </>
        ) : (
          <div className="flex-center" style={{ height: '100%' }}>
            <p className="text-muted">Select a conversation to start chatting</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Chat;
