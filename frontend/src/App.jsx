import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import SubjectSelector from './components/SubjectSelector';
import SearchArea from './components/SearchArea';
import MismatchBanner from './components/MismatchBanner';
import AnswerCard from './components/AnswerCard';
import SourceCard from './components/SourceCard';
import UploadModal from './components/UploadModal';
import EvaluationModal from './components/EvaluationModal';
import { BookOpen, Layers, Sparkles, HelpCircle } from 'lucide-react';

export default function App() {
  const [subjects, setSubjects] = useState([]);
  const [selectedSubject, setSelectedSubject] = useState('Java');
  const [question, setQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [searchResult, setSearchResult] = useState(null);
  const [searchError, setSearchError] = useState(null);

  // Modals
  const [isUploadOpen, setIsUploadOpen] = useState(false);
  const [isEvalOpen, setIsEvalOpen] = useState(false);

  // Load subject statistics
  const fetchSubjects = async () => {
    try {
      const res = await fetch('/api/subjects');
      if (res.ok) {
        const data = await res.json();
        setSubjects(data.subjects || []);
        if (data.subjects && data.subjects.length > 0 && !selectedSubject) {
          setSelectedSubject(data.subjects[0].subject);
        }
      }
    } catch (err) {
      console.warn('Could not load subjects from API:', err);
    }
  };

  useEffect(() => {
    fetchSubjects();
  }, []);

  const handleSearch = async (queryToSearch, subjectOverride, forceSearch = false) => {
    const q = (queryToSearch || question).trim();
    const subj = subjectOverride || selectedSubject;
    if (!q) return;

    setIsLoading(true);
    setSearchError(null);

    try {
      const res = await fetch('/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          subject: subj,
          question: q,
          top_k: 5,
          force_search: forceSearch
        })
      });

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || `Server error (HTTP ${res.status})`);
      }

      const data = await res.json();
      setSearchResult(data);
    } catch (err) {
      setSearchError(err.message);
      setSearchResult(null);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSwitchSubject = (newSubject) => {
    setSelectedSubject(newSubject);
    if (question) {
      handleSearch(question, newSubject, false);
    }
  };

  const handleForceSearch = () => {
    if (question) {
      handleSearch(question, selectedSubject, true);
    }
  };

  const totalDocs = subjects.reduce((acc, s) => acc + s.doc_count, 0);
  const totalChunks = subjects.reduce((acc, s) => acc + s.chunk_count, 0);

  return (
    <div className="app-container">
      {/* Header */}
      <Header
        totalDocs={totalDocs}
        totalChunks={totalChunks}
        onOpenUpload={() => setIsUploadOpen(true)}
        onOpenEval={() => setIsEvalOpen(true)}
      />

      <main className="main-layout">
        <div className="glass-panel">
          {/* Step 1: Subject Selection */}
          <SubjectSelector
            subjects={subjects}
            selectedSubject={selectedSubject}
            onSelectSubject={(s) => {
              setSelectedSubject(s);
              // Clear previous results when manually switching subject
              if (searchResult && searchResult.subject !== s) {
                setSearchResult(null);
              }
            }}
          />

          {/* Step 2: Natural Language Query & Scenarios */}
          <SearchArea
            question={question}
            setQuestion={setQuestion}
            onSearch={(q, s) => handleSearch(q, s)}
            isLoading={isLoading}
            selectedSubject={selectedSubject}
            onSelectSubject={(s) => setSelectedSubject(s)}
          />
        </div>

        {/* Search Error Alert */}
        {searchError && (
          <div style={{
            padding: '16px 20px',
            background: 'var(--danger-bg)',
            border: '1px solid rgba(239, 68, 68, 0.35)',
            borderRadius: 'var(--radius-md)',
            color: '#fca5a5',
            fontSize: '14px'
          }}>
            <strong>Error:</strong> {searchError}
          </div>
        )}

        {/* Subject Mismatch Warning Banner */}
        {searchResult && !searchResult.subject_match && searchResult.mismatch_warning && (
          <MismatchBanner
            warningText={searchResult.mismatch_warning}
            selectedSubject={searchResult.subject}
            suggestedSubject={searchResult.suggested_subject}
            onSwitchSubject={handleSwitchSubject}
            onForceSearch={handleForceSearch}
          />
        )}

        {/* Search Results Display */}
        {searchResult && (
          <div className="results-grid">
            {/* Grounded RAG Answer Column */}
            <div>
              <AnswerCard
                answer={searchResult.answer}
                subject={searchResult.subject}
                question={searchResult.question}
                relevance={searchResult.relevance}
                relevanceScore={searchResult.relevance_score}
                executionTimeMs={searchResult.execution_time_ms}
                sourcesCount={searchResult.sources.length}
              />
            </div>

            {/* Source Citations Column */}
            <div>
              <div className="section-header" style={{ marginBottom: '12px' }}>
                <span className="section-title">
                  <BookOpen size={16} />
                  <span>Retrieved Courseware Sources ({searchResult.sources.length})</span>
                </span>
              </div>

              {searchResult.sources.length > 0 ? (
                <div className="sources-panel">
                  {searchResult.sources.map((chunk, idx) => (
                    <SourceCard key={chunk.chunk_id || idx} chunk={chunk} index={idx} />
                  ))}
                </div>
              ) : (
                <div className="glass-panel" style={{ textAlign: 'center', padding: '36px 20px', color: 'var(--text-muted)' }}>
                  <HelpCircle size={32} style={{ margin: '0 auto 10px auto', opacity: 0.5 }} />
                  <p style={{ fontSize: '13px' }}>
                    No source chunks retrieved for <strong>{searchResult.subject.replace('_', ' ')}</strong>.
                  </p>
                </div>
              )}
            </div>
          </div>
        )}
      </main>

      {/* Upload Modal */}
      <UploadModal
        isOpen={isUploadOpen}
        onClose={() => setIsUploadOpen(false)}
        subjects={subjects}
        onUploadSuccess={() => {
          fetchSubjects();
          setIsUploadOpen(false);
        }}
      />

      {/* Evaluation Dashboard Modal */}
      <EvaluationModal
        isOpen={isEvalOpen}
        onClose={() => setIsEvalOpen(false)}
      />
    </div>
  );
}
