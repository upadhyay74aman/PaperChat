import React, { useState, useEffect, useRef } from 'react';
import { Send, MessageSquare, BookOpen, X, ChevronRight } from 'lucide-react';

export default function ChatWindow({ activeDoc, chatHistory, onSendMessage, loading }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || loading || !activeDoc) return;
    onSendMessage(input.trim());
    setInput('');
  };

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory, loading]);

  return (
    <div className="glass-panel chat-section">
      {/* Chat Header */}
      <div className="chat-header">
        <div className={activeDoc ? 'chat-header-dot' : 'chat-header-dot'} style={{ backgroundColor: activeDoc ? 'var(--success)' : 'var(--text-muted)' }}></div>
        <span className="chat-header-title">
          {activeDoc ? `Chatting: ${activeDoc.filename}` : 'Interactive Document Chat'}
        </span>
      </div>

      {/* Messages */}
      <div className="chat-history">
        {chatHistory.length === 0 ? (
          <div className="empty-chat">
            <MessageSquare className="empty-chat-icon" size={48} />
            <h3 className="empty-chat-title">Analyze Documents Instantly</h3>
            <p className="empty-chat-desc">
              Upload a scientific paper, business report, or textbook on the left. Once parsed, ask questions and receive answers cited from the source text.
            </p>
          </div>
        ) : (
          chatHistory.map((msg, index) => (
            <MessageItem key={index} message={msg} />
          ))
        )}
        
        {loading && (
          <div className="message-row bot">
            <div className="message-bubble" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div className="typing-indicator">
                <div className="typing-dot"></div>
                <div className="typing-dot"></div>
                <div className="typing-dot"></div>
              </div>
              <span style={{ color: 'var(--text-secondary)', fontSize: '13px' }}>Reading document...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="chat-input-container">
        <form onSubmit={handleSubmit} className="chat-form">
          <input
            type="text"
            className="chat-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={
              !activeDoc 
                ? "Upload a document to begin chatting..." 
                : "Ask something about the document..."
            }
            disabled={!activeDoc || loading}
          />
          <button 
            type="submit" 
            className="btn-send" 
            disabled={!activeDoc || loading || !input.trim()}
          >
            <Send size={18} />
          </button>
        </form>
      </div>
    </div>
  );
}

// Sub-component for individual message items to manage local state (e.g. active citation popover)
function MessageItem({ message }) {
  const isUser = message.sender === 'user';
  const [selectedCitation, setSelectedCitation] = useState(null);

  // Helper to parse text and inject citation nodes
  const renderMessageText = (text, citations) => {
    if (!text) return null;
    
    // Split the text by brackets enclosing digits e.g. [1], [2]
    const parts = text.split(/(\[\d+\])/g);
    
    return parts.map((part, idx) => {
      const match = part.match(/^\[(\d+)\]$/);
      if (match) {
        const citationId = parseInt(match[1], 10);
        const citation = citations?.find(c => c.id === citationId);
        
        if (citation) {
          return (
            <span
              key={idx}
              className="citation-tag"
              onClick={() => setSelectedCitation(
                selectedCitation?.id === citation.id ? null : citation
              )}
              title={`Source page ${citation.page}`}
            >
              {citationId}
            </span>
          );
        }
      }
      return part;
    });
  };

  return (
    <div className={`message-row ${isUser ? 'user' : 'bot'}`}>
      <div className="message-bubble">
        <div className="message-text">
          {isUser ? message.text : renderMessageText(message.text, message.citations)}
        </div>

        {/* Citations Footer for Bot Messages */}
        {!isUser && message.citations && message.citations.length > 0 && (
          <div className="sources-section">
            <div className="sources-title">
              <BookOpen size={12} />
              Sources Used
            </div>
            <div className="sources-grid">
              {message.citations.map((cit) => (
                <button
                  key={cit.id}
                  className={`source-badge ${selectedCitation?.id === cit.id ? 'highlighted' : ''}`}
                  onClick={() => setSelectedCitation(
                    selectedCitation?.id === cit.id ? null : cit
                  )}
                >
                  <ChevronRight size={10} />
                  <span>[{cit.id}] Page {cit.page}</span>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Inline Popover for Source Content */}
        {!isUser && selectedCitation && (
          <div className="source-snippet-popover">
            <div className="source-snippet-header">
              <span>Source [{selectedCitation.id}] — Page {selectedCitation.page}</span>
              <button className="source-snippet-close" onClick={() => setSelectedCitation(null)}>
                <X size={14} />
              </button>
            </div>
            <div style={{ fontStyle: 'italic', wordBreak: 'break-word' }}>
              "{selectedCitation.text}"
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
