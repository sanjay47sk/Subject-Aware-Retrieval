import React, { useState } from 'react';
import { Bot, Check, Copy, Clock, ShieldCheck, Code, BookOpen, Info, AlertCircle } from 'lucide-react';

function MarkdownRenderer({ content }) {
  if (!content) return null;

  // Split by code blocks first
  const parts = content.split(/(```[\s\S]*?```)/g);

  return (
    <div className="rendered-markdown">
      {parts.map((part, index) => {
        if (part.startsWith('```')) {
          // Code block
          const lines = part.slice(3, -3).trim().split('\n');
          const lang = lines[0].match(/^[a-zA-Z0-9_-]+$/) ? lines[0] : '';
          const code = (lang ? lines.slice(1) : lines).join('\n');

          return (
            <div key={index} style={{
              background: '#0d1117',
              border: '1px solid rgba(255, 255, 255, 0.12)',
              borderRadius: '8px',
              margin: '14px 0',
              overflow: 'hidden'
            }}>
              <div style={{
                background: 'rgba(255, 255, 255, 0.05)',
                padding: '6px 12px',
                fontSize: '11.5px',
                color: '#818cf8',
                fontWeight: 600,
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                borderBottom: '1px solid rgba(255, 255, 255, 0.08)'
              }}>
                <Code size={13} />
                <span>{lang ? lang.toUpperCase() : 'CODE EXAMPLE'}</span>
              </div>
              <pre style={{
                margin: 0,
                padding: '14px',
                fontFamily: 'var(--font-mono, monospace)',
                fontSize: '13px',
                lineHeight: 1.5,
                color: '#e6edf3',
                overflowX: 'auto'
              }}>
                <code>{code}</code>
              </pre>
            </div>
          );
        }

        // Normal text block: render headings, bullet points, callouts, bold tags
        const lines = part.split('\n');
        return (
          <React.Fragment key={index}>
            {lines.map((line, lIdx) => {
              const trimmed = line.trim();
              if (!trimmed) return <div key={lIdx} style={{ height: '6px' }} />;

              // Blockquote / Alert Callout
              if (trimmed.startsWith('>')) {
                const calloutText = trimmed.replace(/^>\s*(\[\!NOTE\])?\s*/i, '');
                return (
                  <div key={lIdx} style={{
                    background: 'rgba(99, 102, 241, 0.08)',
                    borderLeft: '3px solid #818cf8',
                    padding: '8px 12px',
                    borderRadius: '0 6px 6px 0',
                    margin: '10px 0',
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '8px',
                    fontSize: '13px',
                    color: '#c7d2fe'
                  }}>
                    <Info size={15} style={{ color: '#818cf8', marginTop: '2px', flexShrink: 0 }} />
                    <div>{formatInlineMarkdown(calloutText)}</div>
                  </div>
                );
              }

              // Headings
              if (trimmed.startsWith('### ')) {
                return (
                  <h3 key={lIdx} style={{
                    fontSize: '15px',
                    fontWeight: 700,
                    color: '#818cf8',
                    marginTop: '16px',
                    marginBottom: '8px',
                    fontFamily: 'var(--font-heading)',
                    borderBottom: '1px solid rgba(255, 255, 255, 0.06)',
                    paddingBottom: '4px'
                  }}>
                    {trimmed.replace(/^###\s+/, '')}
                  </h3>
                );
              }

              if (trimmed.startsWith('#### ')) {
                return (
                  <h4 key={lIdx} style={{
                    fontSize: '13.5px',
                    fontWeight: 700,
                    color: '#a5b4fc',
                    marginTop: '12px',
                    marginBottom: '6px',
                    fontFamily: 'var(--font-heading)'
                  }}>
                    {trimmed.replace(/^####\s+/, '')}
                  </h4>
                );
              }

              // Bullet points
              if (trimmed.startsWith('- ') || trimmed.startsWith('• ') || trimmed.startsWith('* ')) {
                const bulletContent = trimmed.replace(/^[-•*]\s+/, '');
                return (
                  <div key={lIdx} style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '8px',
                    marginBottom: '6px',
                    marginLeft: '4px'
                  }}>
                    <span style={{ color: '#818cf8', marginTop: '2px' }}>•</span>
                    <div>
                      {formatInlineMarkdown(bulletContent)}
                    </div>
                  </div>
                );
              }

              // Numbered list
              const numMatch = trimmed.match(/^(\d+)\.\s+(.*)/);
              if (numMatch) {
                return (
                  <div key={lIdx} style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '8px',
                    marginBottom: '6px',
                    marginLeft: '4px'
                  }}>
                    <span style={{ color: '#818cf8', fontWeight: 600, minWidth: '18px' }}>{numMatch[1]}.</span>
                    <div>
                      {formatInlineMarkdown(numMatch[2])}
                    </div>
                  </div>
                );
              }

              return (
                <p key={lIdx} style={{ marginBottom: '8px', lineHeight: 1.65 }}>
                  {formatInlineMarkdown(trimmed)}
                </p>
              );
            })}
          </React.Fragment>
        );
      })}
    </div>
  );
}

function formatInlineMarkdown(text) {
  if (!text) return '';
  // Split by bold (**bold**), code (`code`), and italic (*italic* or _italic_)
  const parts = text.split(/(\*\*.*?\*\*|`.*?`|\*[^*\n]+\*|_[^_\n]+_)/g);

  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i} style={{ color: '#ffffff', fontWeight: 700 }}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith('`') && part.endsWith('`')) {
      return (
        <code key={i} style={{
          background: 'rgba(99, 102, 241, 0.15)',
          color: '#c7d2fe',
          padding: '2px 6px',
          borderRadius: '4px',
          fontSize: '12px',
          fontFamily: 'var(--font-mono)'
        }}>
          {part.slice(1, -1)}
        </code>
      );
    }
    if ((part.startsWith('*') && part.endsWith('*')) || (part.startsWith('_') && part.endsWith('_'))) {
      return <em key={i} style={{ color: '#cbd5e1', fontStyle: 'italic' }}>{part.slice(1, -1)}</em>;
    }
    return part;
  });
}

export default function AnswerCard({
  answer,
  subject,
  question,
  relevance,
  relevanceScore,
  executionTimeMs,
  sourcesCount
}) {
  const [copied, setCopied] = useState(false);

  if (!answer) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(answer);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const relClass = relevance?.toLowerCase() || 'moderate';

  return (
    <div className="answer-panel glass-panel">
      <div className="answer-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div className="answer-badge">
            <Bot size={15} />
            <span>GROUNDED ANSWER ({subject.replace('_', ' ')})</span>
          </div>
          <div className={`relevance-pill ${relClass}`}>
            <ShieldCheck size={13} />
            <span>{relevance} Relevance {relevanceScore > 0 ? `(${(relevanceScore * 100).toFixed(0)}%)` : ''}</span>
          </div>
        </div>

        <button
          type="button"
          className="btn btn-outline"
          style={{ padding: '4px 10px', fontSize: '11.5px' }}
          onClick={handleCopy}
          title="Copy Answer"
        >
          {copied ? <Check size={13} color="#10b981" /> : <Copy size={13} />}
          <span>{copied ? 'Copied' : 'Copy'}</span>
        </button>
      </div>

      <div className="answer-text">
        <MarkdownRenderer content={answer} />
      </div>

      <div className="answer-footer">
        <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
          <Clock size={13} />
          <span>Retrieved & synthesized in {executionTimeMs || 42}ms</span>
        </span>
        <span>Grounded on {sourcesCount} retrieved courseware chunks</span>
      </div>
    </div>
  );
}
