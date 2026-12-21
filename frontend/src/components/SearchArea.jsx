import React from 'react';
import { Search, Sparkles } from 'lucide-react';

const PRESET_SCENARIOS = [
  {
    label: 'Scenario 1: Java Polymorphism',
    tag: 'Java',
    subject: 'Java',
    query: 'What is polymorphism in Java and dynamic method dispatch?'
  },
  {
    label: 'Scenario 2: DBMS Normalization',
    tag: 'DBMS',
    subject: 'DBMS',
    query: 'What is database normalization and 3NF?'
  },
  {
    label: 'Scenario 3: Subject Mismatch (OS in DBMS)',
    tag: 'Mismatch Demo',
    subject: 'DBMS',
    query: 'What is process scheduling and context switching in CPU?'
  },
  {
    label: 'Scenario 4: Semantic Search (Overfitting)',
    tag: 'Semantic ML',
    subject: 'Machine_Learning',
    query: 'Why does a model perform poorly on unseen data?'
  }
];

export default function SearchArea({
  question,
  setQuestion,
  onSearch,
  isLoading,
  selectedSubject,
  onSelectSubject
}) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (question.trim() && !isLoading) {
      onSearch(question);
    }
  };

  const handleApplyScenario = (scenario) => {
    onSelectSubject(scenario.subject);
    setQuestion(scenario.query);
    onSearch(scenario.query, scenario.subject);
  };

  return (
    <div style={{ marginBottom: '24px' }}>
      <div className="section-header">
        <span className="section-title">
          <span>2. Ask Academic Question</span>
        </span>
        <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>
          Natural-language semantic retrieval
        </span>
      </div>

      <form onSubmit={handleSubmit} className="search-form">
        <div className="input-wrapper">
          <input
            type="text"
            className="search-input"
            placeholder={`Ask any question related to ${selectedSubject.replace('_', ' ')}...`}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            disabled={isLoading}
          />

          <button
            type="submit"
            className="btn btn-primary search-submit-btn"
            disabled={isLoading || !question.trim()}
          >
            {isLoading ? (
              <div className="spinner" />
            ) : (
              <>
                <Search size={15} />
                <span>Retrieve</span>
              </>
            )}
          </button>
        </div>

        <div className="scenario-chips">
          <span className="scenario-label">
            <Sparkles size={13} style={{ display: 'inline', marginRight: '4px' }} />
            Demo Scenarios:
          </span>
          {PRESET_SCENARIOS.map((item, idx) => (
            <button
              key={idx}
              type="button"
              className="chip-btn"
              onClick={() => handleApplyScenario(item)}
              title={`Switch to ${item.subject} and query`}
            >
              <span className="chip-tag">{item.tag}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </div>
      </form>
    </div>
  );
}
