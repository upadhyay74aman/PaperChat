import React, { useState, useRef } from 'react';
import { Upload, FileText, CheckCircle2, AlertTriangle, RefreshCw, Layers } from 'lucide-react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function UploadZone({ activeDoc, onUploadSuccess, onReset }) {
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [progress, setProgress] = useState(0);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      processFile(files[0]);
    }
  };

  const handleFileChange = (e) => {
    const files = e.target.files;
    if (files.length > 0) {
      processFile(files[0]);
    }
  };

  const processFile = async (file) => {
    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
      setError('Invalid file format. Please upload a PDF.');
      return;
    }

    setError(null);
    setLoading(true);
    setProgress(15);

    const formData = new FormData();
    formData.append('file', file);

    try {
      // 1. Submit the document upload job
      const response = await fetch(`${API_URL}/api/upload`, {
        method: 'POST',
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Failed to upload PDF');
      }

      const docId = data.document_id;
      setProgress(30);

      // 2. Poll the status endpoint until processing completes
      let pollInterval;
      let virtualProgress = 30;

      const pollStatus = async () => {
        try {
          const statusRes = await fetch(`${API_URL}/api/documents/${docId}/status`);
          const statusData = await statusRes.json();

          if (!statusRes.ok) {
            throw new Error(statusData.detail || 'Failed to retrieve indexing status');
          }

          if (statusData.status === 'completed') {
            clearInterval(pollInterval);
            setProgress(100);
            setTimeout(() => {
              // Trigger success callback with final metadata
              onUploadSuccess({
                document_id: docId,
                filename: statusData.filename,
                total_chunks: statusData.total_chunks,
              });
              setLoading(false);
              setProgress(0);
            }, 600);
          } else if (statusData.status === 'failed') {
            clearInterval(pollInterval);
            throw new Error(statusData.error || 'Document indexing failed');
          } else {
            // Still processing: increment virtual progress up to 95%
            virtualProgress = Math.min(95, virtualProgress + 5);
            setProgress(virtualProgress);
          }
        } catch (pollErr) {
          clearInterval(pollInterval);
          setError(pollErr.message || 'Error occurred during processing.');
          setLoading(false);
          setProgress(0);
        }
      };

      // Poll every 1.5 seconds
      pollInterval = setInterval(pollStatus, 1500);

    } catch (err) {
      console.error(err);
      setError(err.message || 'Server error occurred during upload.');
      setLoading(false);
      setProgress(0);
    }
  };

  const triggerFileSelect = () => {
    if (fileInputRef.current) {
      fileInputRef.current.click();
    }
  };

  return (
    <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept=".pdf,application/pdf"
        style={{ display: 'none' }}
      />

      {!activeDoc ? (
        <>
          <div
            className={`upload-zone ${isDragging ? 'dragging' : ''}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={triggerFileSelect}
          >
            <Upload className="upload-icon" size={40} />
            <h3 className="upload-title">Upload research paper</h3>
            <p className="upload-subtitle">Drag and drop your PDF here, or click to browse</p>
          </div>

          {loading && (
            <div className="progress-container">
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: 'var(--text-secondary)', marginBottom: '6px' }}>
                <span>Parsing PDF & generating embeddings...</span>
                <span>{progress}%</span>
              </div>
              <div className="progress-bar-bg">
                <div className="progress-bar-fill" style={{ width: `${progress}%` }}></div>
              </div>
            </div>
          )}

          {error && (
            <div style={{
              display: 'flex',
              gap: '10px',
              background: 'rgba(239, 68, 68, 0.1)',
              border: '1px solid rgba(239, 68, 68, 0.2)',
              borderRadius: '8px',
              padding: '12px',
              color: '#ef4444',
              fontSize: '13px'
            }}>
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
              <div>{error}</div>
            </div>
          )}
        </>
      ) : (
        <div className="doc-info-card">
          <div className="doc-info-header">
            <div className="doc-file-icon">
              <FileText size={24} />
            </div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <h4 className="doc-title">{activeDoc.filename}</h4>
              <p className="doc-meta">Status: Ingested & Indexed</p>
            </div>
            <CheckCircle2 size={20} style={{ color: 'var(--success)' }} />
          </div>

          <div className="doc-stats-grid">
            <div className="stat-item">
              <div className="stat-val">{activeDoc.total_chunks}</div>
              <div className="stat-lbl">Semantic Chunks</div>
            </div>
            <div className="stat-item">
              <div className="stat-val">FAISS</div>
              <div className="stat-lbl">Vector Index</div>
            </div>
          </div>

          <button className="btn-reset" onClick={onReset}>
            <RefreshCw size={14} />
            Upload New Document
          </button>
        </div>
      )}
    </div>
  );
}
