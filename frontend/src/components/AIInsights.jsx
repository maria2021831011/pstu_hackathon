import { useState } from 'react';

import { getAIInsights } from '../services/aiInsightService';
import { formatCurrency } from '../utils/formatters';

const CATEGORY_PALETTE = [
  '#4f46e5',
  '#0ea5e9',
  '#8b5cf6',
  '#ec4899',
  '#16a34a',
];

function ScoreRing({ score = 0, label = '' }) {
  const radius = 38;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (Math.max(0, Math.min(100, score)) / 100) * circumference;

  return (
    <div className="ai-score-ring" aria-label={`Health score ${score}, ${label}`}>
      <svg width="96" height="96" viewBox="0 0 96 96">
        <circle
          cx="48"
          cy="48"
          r={radius}
          stroke="rgba(99, 102, 241, 0.15)"
          strokeWidth="10"
          fill="none"
        />
        <circle
          cx="48"
          cy="48"
          r={radius}
          stroke="url(#aiGrad)"
          strokeWidth="10"
          strokeLinecap="round"
          fill="none"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform="rotate(-90 48 48)"
          style={{ transition: 'stroke-dashoffset 0.8s ease' }}
        />
        <defs>
          <linearGradient id="aiGrad" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#4f46e5" />
            <stop offset="100%" stopColor="#0ea5e9" />
          </linearGradient>
        </defs>
      </svg>
      <div className="ai-score-ring-text">
        <strong>{score}</strong>
        <small>{label}</small>
      </div>
    </div>
  );
}

function CategoryBar({ item, total, accent }) {
  const percentOfMax = total > 0 ? Math.min(100, (item.total / total) * 100) : 0;
  return (
    <div className="ai-category-row">
      <div className="ai-category-meta">
        <span className="ai-category-dot" style={{ background: accent }} />
        <strong>{item.category}</strong>
        <span className="ai-category-percent">{item.percentage}%</span>
      </div>
      <div className="ai-category-track">
        <div
          className="ai-category-fill"
          style={{ width: `${percentOfMax}%`, background: accent }}
        />
      </div>
      <div className="ai-category-amount">
        <strong>{formatCurrency(item.total)}</strong>
        <small>{item.count} txns</small>
      </div>
    </div>
  );
}

function MonthlyRow({ row, currency }) {
  const positive = row.net >= 0;
  return (
    <div className="ai-monthly-row">
      <strong>{row.month}</strong>
      <div className="ai-monthly-figures">
        <span title="Spent">−{formatCurrency(row.spent)}</span>
        <span title="Received" className="ai-received">+{formatCurrency(row.received)}</span>
        <span className={`ai-net ${positive ? 'positive' : 'negative'}`}>
          {positive ? '+' : ''}
          {formatCurrency(row.net)}
        </span>
      </div>
    </div>
  );
}

export default function AIInsights() {
  const [insights, setInsights] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const generate = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await getAIInsights();
      setInsights(data);
    } catch (err) {
      setError(
        err.response?.data?.detail || 'Unable to generate insights right now. Please try again.',
      );
    } finally {
      setLoading(false);
    }
  };

  const topCategoryMax = insights?.top_categories?.[0]?.total || 0;

  return (
    <section className="panel ai-insights-panel" aria-live="polite">
      <div className="panel-header">
        <div>
          <span className="eyebrow">AI Smart Spending Assistant</span>
          <h3 className="ai-insights-title">AI Insights</h3>
        </div>
        <button
          type="button"
          className="button ai-generate-btn"
          onClick={generate}
          disabled={loading}
        >
          {loading ? (
            <>
              <span className="ai-spinner" aria-hidden="true" />
              Analyzing…
            </>
          ) : insights ? (
            'Regenerate'
          ) : (
            'Generate AI Insight'
          )}
        </button>
      </div>

      {error && <div className="status-message error">{error}</div>}

      {!insights && !loading && !error && (
        <div className="ai-insights-empty">
          <div className="ai-insights-empty-icon" aria-hidden="true">✨</div>
          <h4>Get a personalized view of your spending</h4>
          <p>
            We'll analyze your transaction history to surface top categories,
            unusual expenses, monthly summaries and saving tips — all in one click.
          </p>
        </div>
      )}

      {loading && !insights && (
        <div className="ai-insights-skeleton" aria-hidden="true">
          <div className="ai-skeleton-row" />
          <div className="ai-skeleton-row short" />
          <div className="ai-skeleton-row" />
        </div>
      )}

      {insights && (
        <div className="ai-insights-grid">
          <div className="ai-insight-card ai-insight-hero">
            <ScoreRing score={insights.health_score} label={insights.health_label} />
            <div>
              <span className="eyebrow">Financial health</span>
              <p className="ai-insight-message">{insights.health_insight}</p>
            </div>
          </div>

          <div className="ai-insight-card">
            <div className="ai-insight-card-header">
              <h4>Top spending categories</h4>
              <small>{formatCurrency(insights.totals.spent)} total</small>
            </div>
            {insights.top_categories.length ? (
              <div className="ai-category-stack">
                {insights.top_categories.map((item, idx) => (
                  <CategoryBar
                    key={`${item.category}-${idx}`}
                    item={item}
                    total={topCategoryMax}
                    accent={CATEGORY_PALETTE[idx % CATEGORY_PALETTE.length]}
                  />
                ))}
              </div>
            ) : (
              <div className="empty-state">No outgoing transactions yet.</div>
            )}
          </div>

          <div className="ai-insight-card">
            <div className="ai-insight-card-header">
              <h4>Monthly summary</h4>
              <small>Last 3 months</small>
            </div>
            {insights.monthly_summary.length ? (
              <div className="ai-monthly-stack">
                {insights.monthly_summary.map((row, idx) => (
                  <MonthlyRow key={`${row.month}-${idx}`} row={row} currency={insights.currency} />
                ))}
              </div>
            ) : (
              <div className="empty-state">Not enough history yet.</div>
            )}
          </div>

          <div className="ai-insight-card">
            <div className="ai-insight-card-header">
              <h4>Unusual expenses</h4>
              <small>{insights.unusual_expenses.length} flagged</small>
            </div>
            {insights.unusual_expenses.length ? (
              <div className="list-stack">
                {insights.unusual_expenses.map((tx) => (
                  <div key={tx.transaction_id || `${tx.counterparty}-${tx.amount}`} className="list-row ai-unusual-row">
                    <div>
                      <strong>{formatCurrency(tx.amount)}</strong>
                      <small>{tx.note}</small>
                    </div>
                    <div className="row-meta">
                      <span className="pill info">Spike</span>
                      <small>{new Date(tx.created_at).toLocaleDateString('en-GB', { day: '2-digit', month: 'short' })}</small>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="empty-state">No outliers detected. Nice and consistent.</div>
            )}
          </div>

          <div className="ai-insight-card ai-suggestions-card">
            <div className="ai-insight-card-header">
              <h4>Saving suggestions</h4>
              <small>Personalized for you</small>
            </div>
            {insights.suggestions.length ? (
              <ul className="ai-suggestions-list">
                {insights.suggestions.map((tip, idx) => (
                  <li key={`${tip.title}-${idx}`}>
                    <strong>{tip.title}</strong>
                    <p>{tip.detail}</p>
                    {tip.potential_savings > 0 && (
                      <small>Potential save: {formatCurrency(tip.potential_savings)}</small>
                    )}
                  </li>
                ))}
              </ul>
            ) : (
              <div className="empty-state">Looking good — no urgent tweaks.</div>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
