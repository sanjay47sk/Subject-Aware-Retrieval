import React from 'react';
import { AlertTriangle, ArrowRight, CornerDownRight } from 'lucide-react';

export default function MismatchBanner({
  warningText,
  selectedSubject,
  suggestedSubject,
  onSwitchSubject,
  onForceSearch
}) {
  if (!warningText || !suggestedSubject) return null;

  const displaySelected = selectedSubject.replace('_', ' ');
  const displaySuggested = suggestedSubject.replace('_', ' ');

  return (
    <div className="mismatch-alert">
      <div className="mismatch-icon">
        <AlertTriangle size={26} />
      </div>

      <div className="mismatch-content">
        <div className="mismatch-title">
          Subject Mismatch Detected: Question outside of {displaySelected}
        </div>

        <div className="mismatch-desc">
          <p style={{ marginBottom: '6px' }}>{warningText}</p>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            fontSize: '12.5px',
            background: 'rgba(0, 0, 0, 0.25)',
            padding: '8px 12px',
            borderRadius: '6px'
          }}>
            <span>Active Subject: <strong style={{ color: '#fed7aa' }}>{displaySelected}</strong></span>
            <ArrowRight size={13} color="#f59e0b" />
            <span>Detected Courseware: <strong style={{ color: '#86efac' }}>{displaySuggested}</strong></span>
          </div>
        </div>

        <div className="mismatch-actions">
          <button
            type="button"
            className="btn btn-warning"
            onClick={() => onSwitchSubject(suggestedSubject)}
          >
            <span>Switch to {displaySuggested} & Search</span>
            <CornerDownRight size={15} />
          </button>

          <button
            type="button"
            className="btn btn-outline"
            onClick={onForceSearch}
            style={{ color: '#fef3c7', borderColor: 'rgba(245, 158, 11, 0.4)' }}
          >
            <span>Search {displaySelected} Anyway</span>
          </button>
        </div>
      </div>
    </div>
  );
}
