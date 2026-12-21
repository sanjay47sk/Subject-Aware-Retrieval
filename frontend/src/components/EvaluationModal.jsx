import React, { useState, useEffect } from 'react';
import { X, BarChart3, RefreshCw, CheckCircle, ShieldAlert, Cpu } from 'lucide-react';

export default function EvaluationModal({ isOpen, onClose }) {
  const [loading, setLoading] = useState(false);
  const [evalData, setEvalData] = useState(null);
  const [error, setError] = useState(null);

  const fetchEvaluation = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/evaluate');
      if (!res.ok) throw new Error(`HTTP ${res.status}: Failed to run evaluation.`);
      const data = await res.json();
      setEvalData(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen && !evalData) {
      fetchEvaluation();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" style={{ maxWidth: '850px' }} onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <BarChart3 size={20} color="#818cf8" />
            <span>Subject-Aware Retrieval Evaluation & Benchmarking</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <button
              className="btn btn-outline"
              style={{ padding: '4px 10px', fontSize: '11.5px' }}
              onClick={fetchEvaluation}
              disabled={loading}
              title="Re-run Benchmarks"
            >
              <RefreshCw size={12} className={loading ? 'spinner' : ''} />
              <span>Re-run</span>
            </button>
            <button className="modal-close-btn" onClick={onClose}>
              <X size={18} />
            </button>
          </div>
        </div>

        {loading && !evalData && (
          <div style={{ padding: '60px 0', textAlign: 'center', color: 'var(--text-secondary)' }}>
            <div className="spinner" style={{ margin: '0 auto 16px auto', width: '32px', height: '32px' }} />
            <p>Evaluating subject-aware retrieval vs generic vector search across academic test queries...</p>
          </div>
        )}

        {error && (
          <div style={{ padding: '16px', background: 'var(--danger-bg)', color: '#f87171', borderRadius: '8px', marginBottom: '16px' }}>
            {error}
          </div>
        )}

        {evalData && (
          <div>
            {/* Metric Summary Grid */}
            <div className="eval-metric-grid">
              <div className="metric-box">
                <div className="metric-value" style={{ color: '#34d399' }}>
                  {evalData.metrics.in_domain_precision_at_5_subject_filtered}
                </div>
                <div className="metric-title">Subject-Filtered Precision@5</div>
              </div>

              <div className="metric-box">
                <div className="metric-value" style={{ color: '#f59e0b' }}>
                  {evalData.metrics.in_domain_precision_at_5_generic_unfiltered}
                </div>
                <div className="metric-title">Generic Unfiltered Precision@5</div>
              </div>

              <div className="metric-box">
                <div className="metric-value" style={{ color: '#818cf8' }}>
                  {evalData.metrics.precision_improvement}
                </div>
                <div className="metric-title">Subject Accuracy Gain</div>
              </div>
            </div>

            {/* Test Case Table */}
            <div style={{ overflowX: 'auto', marginBottom: '20px' }}>
              <table className="eval-table">
                <thead>
                  <tr>
                    <th>Test Query</th>
                    <th>Category</th>
                    <th>Selected / True</th>
                    <th>Filtered P@5</th>
                    <th>Unfiltered P@5</th>
                    <th>Unfiltered Top Subject</th>
                  </tr>
                </thead>
                <tbody>
                  {evalData.benchmarks.map((b, idx) => (
                    <tr key={idx}>
                      <td style={{ fontWeight: 600, maxWidth: '220px', fontSize: '12px' }}>
                        {b.query}
                      </td>
                      <td style={{ fontSize: '11px', color: 'var(--text-muted)' }}>
                        {b.category}
                      </td>
                      <td>
                        <span style={{ fontSize: '11.5px', color: 'var(--text-secondary)' }}>
                          {b.selected_subject} / <strong>{b.true_subject}</strong>
                        </span>
                      </td>
                      <td>
                        <span style={{
                          color: '#34d399',
                          fontWeight: 700,
                          background: 'rgba(16, 185, 129, 0.1)',
                          padding: '2px 6px',
                          borderRadius: '4px'
                        }}>
                          {b.filtered_precision_at_k}%
                        </span>
                      </td>
                      <td>
                        <span style={{
                          color: b.unfiltered_precision_at_k < 100 ? '#fbbf24' : '#34d399',
                          fontWeight: 700,
                          background: 'rgba(255, 255, 255, 0.05)',
                          padding: '2px 6px',
                          borderRadius: '4px'
                        }}>
                          {b.unfiltered_precision_at_k}%
                        </span>
                      </td>
                      <td style={{ fontSize: '11.5px', color: b.unfiltered_top_subject !== b.true_subject ? '#f87171' : 'var(--text-secondary)' }}>
                        {b.unfiltered_top_subject}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Conclusion Alert */}
            <div style={{
              background: 'rgba(99, 102, 241, 0.08)',
              border: '1px solid rgba(99, 102, 241, 0.25)',
              borderRadius: 'var(--radius-md)',
              padding: '14px 16px',
              fontSize: '12.5px',
              color: '#c7d2fe',
              lineHeight: 1.6
            }}>
              <strong>Evaluation Finding:</strong> {evalData.conclusion}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
