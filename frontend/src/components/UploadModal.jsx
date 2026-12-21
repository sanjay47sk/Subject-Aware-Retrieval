import React, { useState, useRef } from 'react';
import { X, UploadCloud, CheckCircle2, AlertCircle, FileCheck } from 'lucide-react';

export default function UploadModal({ isOpen, onClose, subjects, onUploadSuccess }) {
  const [selectedSubject, setSelectedSubject] = useState('Java');
  const [customSubject, setCustomSubject] = useState('');
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [statusMsg, setStatusMsg] = useState(null);
  const fileInputRef = useRef(null);

  if (!isOpen) return null;

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const f = e.target.files[0];
      if (f.name.toLowerCase().endsWith('.pdf')) {
        setFile(f);
        setStatusMsg(null);
      } else {
        setStatusMsg({ type: 'error', text: 'Please select a valid PDF file.' });
      }
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setStatusMsg({ type: 'error', text: 'Please choose a PDF file to upload.' });
      return;
    }

    const targetSubject = selectedSubject === '__custom__' ? customSubject.trim() : selectedSubject;
    if (!targetSubject) {
      setStatusMsg({ type: 'error', text: 'Please specify a target subject.' });
      return;
    }

    setIsUploading(true);
    setStatusMsg(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('subject', targetSubject);

    try {
      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });

      const data = await res.json();
      if (res.ok && data.success) {
        setStatusMsg({
          type: 'success',
          text: `Successfully ingested "${data.filename}" into "${data.subject}"! Added ${data.chunks_added} chunks to vector store.`
        });
        setFile(null);
        if (onUploadSuccess) onUploadSuccess();
      } else {
        setStatusMsg({ type: 'error', text: data.detail || 'Upload failed. Please try again.' });
      }
    } catch (err) {
      setStatusMsg({ type: 'error', text: `Upload failed: ${err.message}` });
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <UploadCloud size={20} color="#818cf8" />
            <span>Add Custom Courseware PDF</span>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleUpload}>
          <div style={{ marginBottom: '18px' }}>
            <label style={{ display: 'block', fontSize: '13px', fontWeight: 600, marginBottom: '8px', color: 'var(--text-secondary)' }}>
              Assign to Academic Subject
            </label>
            <select
              value={selectedSubject}
              onChange={(e) => setSelectedSubject(e.target.value)}
              style={{
                width: '100%',
                padding: '12px 14px',
                background: 'var(--bg-primary)',
                border: '1px solid var(--border-subtle)',
                borderRadius: 'var(--radius-md)',
                color: 'var(--text-primary)',
                fontSize: '14px',
                outline: 'none'
              }}
            >
              {subjects.map((s) => (
                <option key={s.subject} value={s.subject}>
                  {s.display_name || s.subject.replace('_', ' ')}
                </option>
              ))}
              <option value="__custom__">+ Add New Subject Category...</option>
            </select>
          </div>

          {selectedSubject === '__custom__' && (
            <div style={{ marginBottom: '18px' }}>
              <label style={{ display: 'block', fontSize: '13px', fontWeight: 600, marginBottom: '8px', color: 'var(--text-secondary)' }}>
                New Subject Name
              </label>
              <input
                type="text"
                placeholder="e.g. Computer_Networks"
                value={customSubject}
                onChange={(e) => setCustomSubject(e.target.value)}
                style={{
                  width: '100%',
                  padding: '12px 14px',
                  background: 'var(--bg-primary)',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-md)',
                  color: 'var(--text-primary)',
                  fontSize: '14px',
                  outline: 'none'
                }}
              />
            </div>
          )}

          <div
            className="dropzone"
            onClick={() => fileInputRef.current?.click()}
            style={{ marginBottom: '20px' }}
          >
            <input
              type="file"
              ref={fileInputRef}
              accept=".pdf"
              style={{ display: 'none' }}
              onChange={handleFileChange}
            />
            {file ? (
              <div>
                <FileCheck size={36} color="#10b981" style={{ margin: '0 auto 8px auto' }} />
                <div style={{ fontWeight: 700, fontSize: '14px', color: '#ffffff' }}>{file.name}</div>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                  {(file.size / 1024).toFixed(1)} KB • Click to change file
                </div>
              </div>
            ) : (
              <div>
                <UploadCloud size={36} color="#818cf8" style={{ margin: '0 auto 8px auto' }} />
                <div style={{ fontWeight: 700, fontSize: '14px', color: '#ffffff' }}>
                  Click to select PDF course notes
                </div>
                <div style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
                  PyMuPDF will automatically extract pages and generate embeddings
                </div>
              </div>
            )}
          </div>

          {statusMsg && (
            <div style={{
              padding: '12px 16px',
              borderRadius: 'var(--radius-md)',
              marginBottom: '18px',
              fontSize: '13px',
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              background: statusMsg.type === 'success' ? 'var(--success-bg)' : 'var(--danger-bg)',
              color: statusMsg.type === 'success' ? '#34d399' : '#f87171',
              border: `1px solid ${statusMsg.type === 'success' ? 'var(--success-border)' : 'rgba(239, 68, 68, 0.3)'}`
            }}>
              {statusMsg.type === 'success' ? <CheckCircle2 size={16} /> : <AlertCircle size={16} />}
              <span>{statusMsg.text}</span>
            </div>
          )}

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px' }}>
            <button type="button" className="btn btn-secondary" onClick={onClose} disabled={isUploading}>
              Close
            </button>
            <button type="submit" className="btn btn-primary" disabled={isUploading || !file}>
              {isUploading ? <div className="spinner" /> : 'Ingest & Index PDF'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
