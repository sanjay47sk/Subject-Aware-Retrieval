import React from 'react';
import { Code, Database, Cpu, BrainCircuit, Check } from 'lucide-react';

const SUBJECT_ICONS = {
  Java: <Code size={18} />,
  DBMS: <Database size={18} />,
  Operating_Systems: <Cpu size={18} />,
  Machine_Learning: <BrainCircuit size={18} />
};

export default function SubjectSelector({ subjects, selectedSubject, onSelectSubject }) {
  // Default fallback subjects if backend list is loading
  const displaySubjects = subjects.length > 0 ? subjects : [
    { subject: 'Java', display_name: 'Java Programming', doc_count: 3, chunk_count: 6 },
    { subject: 'DBMS', display_name: 'Database Management', doc_count: 3, chunk_count: 6 },
    { subject: 'Operating_Systems', display_name: 'Operating Systems', doc_count: 3, chunk_count: 6 },
    { subject: 'Machine_Learning', display_name: 'Machine Learning', doc_count: 3, chunk_count: 6 }
  ];

  return (
    <div style={{ marginBottom: '20px' }}>
      <div className="section-header">
        <span className="section-title">
          <span>1. Select Academic Subject</span>
        </span>
        <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
          Retrieval will be strictly constrained to this subject
        </span>
      </div>

      <div className="subject-grid">
        {displaySubjects.map((item) => {
          const isActive = selectedSubject.toLowerCase() === item.subject.toLowerCase();
          const icon = SUBJECT_ICONS[item.subject] || <Code size={18} />;

          return (
            <button
              key={item.subject}
              type="button"
              className={`subject-card ${isActive ? 'active' : ''}`}
              onClick={() => onSelectSubject(item.subject)}
            >
              <div className="subject-card-top">
                <div className="subject-icon">
                  {icon}
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <span className="subject-badge">{item.doc_count} PDFs</span>
                  {isActive && (
                    <span style={{
                      width: '18px',
                      height: '18px',
                      borderRadius: '50%',
                      background: 'var(--accent-primary)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#ffffff'
                    }}>
                      <Check size={11} strokeWidth={3} />
                    </span>
                  )}
                </div>
              </div>

              <div>
                <div className="subject-name">{item.display_name || item.subject.replace('_', ' ')}</div>
                <div className="subject-meta">{item.chunk_count} indexed chunks</div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
