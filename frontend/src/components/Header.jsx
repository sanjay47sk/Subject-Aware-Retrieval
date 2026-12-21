import React from 'react';
import { BookOpen, BarChart2, UploadCloud, Layers } from 'lucide-react';

export default function Header({ totalDocs, totalChunks, onOpenUpload, onOpenEval }) {
  return (
    <header className="header-wrapper">
      <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
        <div style={{
          width: '44px',
          height: '44px',
          borderRadius: '12px',
          background: 'var(--accent-gradient)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 0 20px rgba(99, 102, 241, 0.4)',
          color: '#ffffff'
        }}>
          <BookOpen size={22} />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span className="brand-badge">EDU-02 PROTOTYPE</span>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>• Academic Search</span>
          </div>
          <h1 className="brand-title">Subject-Aware Retrieval System</h1>
        </div>
      </div>

      <div className="header-actions">
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '12px',
          padding: '6px 14px',
          background: 'rgba(255, 255, 255, 0.04)',
          borderRadius: '999px',
          fontSize: '12px',
          color: 'var(--text-secondary)'
        }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
            <Layers size={13} color="#818cf8" />
            <strong>{totalDocs || 12}</strong> PDFs
          </span>
          <span style={{ color: 'var(--border-subtle)' }}>|</span>
          <span><strong>{totalChunks || 24}</strong> Vector Chunks</span>
        </div>

        <button className="btn btn-secondary" onClick={onOpenEval} title="Open Benchmarks">
          <BarChart2 size={15} />
          <span>Evaluation</span>
        </button>

        <button className="btn btn-primary" onClick={onOpenUpload} title="Upload Courseware PDF">
          <UploadCloud size={15} />
          <span>Add My PDF</span>
        </button>
      </div>
    </header>
  );
}
