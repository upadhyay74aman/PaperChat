import React, { useState } from 'react';
import { Sparkles, HelpCircle, FileText, Cpu, ArrowRight } from 'lucide-react';
import UploadZone from './components/UploadZone';
import ChatWindow from './components/ChatWindow';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function App() {
  const [activeDoc, setActiveDoc] = useState(null);
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleUploadSuccess = (docData) => {
    setActiveDoc(docData);
    setChatHistory([]); // Clear chat for new document context
  };

  const handleReset = () => {
    setActiveDoc(null);
    setChatHistory([]);
  };

  const handleSendMessage = async (question) => {
    // 1. Append user query to chat history
    const userMessage = { sender: 'user', text: question };
    setChatHistory((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      // 2. Query backend RAG endpoint
      const response = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          document_id: activeDoc.document_id,
          question: question,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to query the document');
      }

      // 3. Append bot response with citations
      const botMessage = {
        sender: 'bot',
        text: data.answer,
        citations: data.citations,
      };
      setChatHistory((prev) => [...prev, botMessage]);
    } catch (err) {
      console.error(err);
      // Append an system error bubble
      setChatHistory((prev) => [
        ...prev,
        {
          sender: 'bot',
          text: `⚠️ Error: ${err.message || 'Could not fetch response from server. Make sure the backend is running and Gemini API key is configured.'}`,
          citations: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header glass-panel">
        <div className="logo-container">
          <div className="logo-icon">
            <Sparkles size={20} />
          </div>
          <span className="logo-text">PaperChat</span>
          <span className="badge-demo">Gemini RAG</span>
        </div>
        <div style={{ display: 'flex', gap: '8px', alignItems: 'center', fontSize: '13px', color: 'var(--text-secondary)' }}>
          <Cpu size={16} style={{ color: 'var(--accent-primary)' }} />
          <span>gemini-2.5-flash</span>
        </div>
      </header>

      {/* Main Grid Workspace */}
      <main className="main-content">
        {/* Sidebar Panel */}
        <section className="sidebar">
          <UploadZone
            activeDoc={activeDoc}
            onUploadSuccess={handleUploadSuccess}
            onReset={handleReset}
          />

          {/* Guidelines / Tech Card */}
          <div className="glass-panel" style={{ padding: '20px', flex: 1, display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <h4 style={{ fontFamily: 'var(--font-title)', fontWeight: 600, fontSize: '15px', color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <HelpCircle size={16} style={{ color: 'var(--accent-secondary)' }} />
              How it works
            </h4>
            <div style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: '1.6', display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <p>
                <strong>1. Ingestion:</strong> The PDF text is extracted and broken down into semantic, overlapping chunks to preserve local context.
              </p>
              <p>
                <strong>2. Vector Index:</strong> We send chunks to Google's <code>text-embedding-004</code> and index the resulting vectors locally using a high-speed <strong>FAISS</strong> instance.
              </p>
              <p>
                <strong>3. Retrieve & Synthesize:</strong> Chat queries are embedded to scan FAISS for top matching passages. These passages are piped as citations directly into the LLM context.
              </p>
            </div>
            <div style={{ marginTop: 'auto', paddingTop: '12px', borderTop: '1px solid rgba(255, 255, 255, 0.05)', display: 'flex', justifyContent: 'space-between', fontSize: '10px', color: 'var(--text-muted)' }}>
              <span>Backend: FastAPI</span>
              <span>Frontend: React + Vite</span>
            </div>
          </div>
        </section>

        {/* Chat Panel */}
        <section style={{ height: '100%', minHeight: 0 }}>
          <ChatWindow
            activeDoc={activeDoc}
            chatHistory={chatHistory}
            onSendMessage={handleSendMessage}
            loading={loading}
          />
        </section>
      </main>
    </div>
  );
}
