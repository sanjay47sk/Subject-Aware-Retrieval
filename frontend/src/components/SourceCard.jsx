import React, { useState } from 'react';
import { BookOpen, FileText, ChevronDown, ChevronUp, Tag, ShieldCheck } from 'lucide-react';

export default function SourceCard({ chunk, index }) {
  const [isExpanded, setIsExpanded] = useState(false);

  const scorePct = Math.min(100, Math.max(0, Math.round(chunk.score * 100)));
  const relClass = (chunk.relevance_label || 'moderate').toLowerCase();

  const cleanUnit = chunk.unit ? chunk.unit.replace(/[\r\n]+/g, ' ').trim() : null;
  const cleanTopic = chunk.topic ? chunk.topic.replace(/[\r\n]+/g, ' ').trim() : null;

  return (
    <div className="source-card">
      <div className="source-card-header">
        <div className="source-title" title={chunk.source}>
          <FileText size={15} color="#818cf8" style={{ flexShrink: 0 }} />
          <span style={{ fontWeight: 600 }}>{chunk.source}</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          {chunk.relevance_label && (
            <span className={`relevance-pill ${relClass}`} style={{ fontSize: '10.5px', padding: '2px 7px' }}>
              {chunk.relevance_label}
            </span>
          )}
          <div style={{
            fontSize: '11px',
            fontWeight: 700,
            color: 'var(--text-accent)',
            background: 'rgba(99, 102, 241, 0.12)',
            padding: '2px 8px',
            borderRadius: '4px'
          }}>
            #{index + 1}
          </div>
        </div>
      </div>

      <div className="source-meta-row">
        {cleanUnit && (
          <span className="source-meta-item" title={cleanUnit}>
            <BookOpen size={11} style={{ display: 'inline', marginRight: '4px' }} />
            <strong>{cleanUnit}</strong>
          </span>
        )}
        <span className="source-meta-item">
          Page {chunk.page}
        </span>
        {cleanTopic && (
          <span className="source-meta-item" style={{ maxWidth: '200px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={cleanTopic}>
            <Tag size={10} style={{ display: 'inline', marginRight: '4px' }} />
            {cleanTopic}
          </span>
        )}
      </div>

      <div className="source-snippet">
        {isExpanded ? chunk.text : `${chunk.text.substring(0, 180)}...`}
        {chunk.text.length > 180 && (
          <button
            type="button"
            onClick={() => setIsExpanded(!isExpanded)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '2px',
              marginLeft: '6px',
              background: 'transparent',
              border: 'none',
              color: '#818cf8',
              cursor: 'pointer',
              fontSize: '11.5px',
              fontWeight: 600
            }}
          >
            {isExpanded ? <>Less <ChevronUp size={12} /></> : <>More <ChevronDown size={12} /></>}
          </button>
        )}
      </div>

      <div className="source-score-bar-wrap">
        <span>Semantic Match:</span>
        <div className="score-bar-bg">
          <div className="score-bar-fill" style={{ width: `${scorePct}%` }} />
        </div>
        <span style={{ fontWeight: 600, color: 'var(--text-secondary)', fontSize: '11.5px' }}>{scorePct}%</span>
      </div>
    </div>
  );
}
