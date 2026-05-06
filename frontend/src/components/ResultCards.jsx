/**
 * ResultCards.jsx
 * ---------------
 * Renders the 5 analysis result cards:
 *  - Category (with colored badge)
 *  - Priority (urgent/not-urgent badge)
 *  - Sentiment (positive/neutral/negative badge)
 *  - Summary (full-width extractive summary block)
 *  - Suggested Reply Intent (with method label)
 *
 * Also includes a "Copy Results" button.
 *
 * Props:
 *   results - the full analysis object from /analyze-email
 */

import { useState } from "react";

// Map labels to emojis and CSS classes
const CATEGORY_CONFIG = {
  "Work":     { emoji: "💼", cls: "badge-work",     accent: "#4b9eff" },
  "Personal": { emoji: "👤", cls: "badge-personal",  accent: "#fbbf24" },
  "Promotional": { emoji: "🏷️", cls: "badge-promo",  accent: "#7c5cfc" },
  "Spam":     { emoji: "🚫", cls: "badge-spam",      accent: "#f87171" },
  "Support":  { emoji: "🎧", cls: "badge-support",   accent: "#00d4ff" },
};

const PRIORITY_CONFIG = {
  "Urgent":     { emoji: "🔴", cls: "badge-urgent",    accent: "#f87171" },
  "Not Urgent": { emoji: "🟢", cls: "badge-noturgent", accent: "#22d3a5" },
};

const SENTIMENT_CONFIG = {
  "Positive": { emoji: "😊", cls: "badge-positive", accent: "#22d3a5" },
  "Neutral":  { emoji: "😐", cls: "badge-neutral",  accent: "#9898b8" },
  "Negative": { emoji: "😞", cls: "badge-negative", accent: "#f87171" },
};

const INTENT_EMOJIS = {
  "Apology":                  "🙏",
  "Follow-up":                "📬",
  "Confirmation":             "✅",
  "Rejection":                "❌",
  "Request for more details": "🔍",
  "Thank you response":       "🙌",
};

function ConfidenceBar({ value }) {
  const pct = Math.round(value * 100);
  return (
    <div>
      <div className="confidence-bar">
        <div className="confidence-fill" style={{ width: `${pct}%` }} />
      </div>
      <div className="confidence-text">Model confidence: {pct}%</div>
    </div>
  );
}

function CategoryCard({ category, confidence }) {
  const config = CATEGORY_CONFIG[category] || { emoji: "📧", cls: "badge-neutral", accent: "#9898b8" };
  return (
    <div className="result-card" style={{ animationDelay: "0.05s" }}>
      <div className="result-card-accent" style={{ background: config.accent }} />
      <div className="result-label">
        <span>🗂️</span> Category
      </div>
      <div className="result-badge" style={{ background: `${config.accent}1a`, color: config.accent, borderColor: `${config.accent}4d` }}>
        <span>{config.emoji}</span>
        <span>{category}</span>
      </div>
      <ConfidenceBar value={confidence} />
    </div>
  );
}

function PriorityCard({ priority, confidence }) {
  const config = PRIORITY_CONFIG[priority] || PRIORITY_CONFIG["Not Urgent"];
  return (
    <div className="result-card" style={{ animationDelay: "0.10s" }}>
      <div className="result-card-accent" style={{ background: config.accent }} />
      <div className="result-label">
        <span>⚡</span> Priority
      </div>
      <div className="result-badge" style={{ background: `${config.accent}1a`, color: config.accent, borderColor: `${config.accent}4d` }}>
        <span>{config.emoji}</span>
        <span>{priority}</span>
      </div>
      <ConfidenceBar value={confidence} />
    </div>
  );
}

function SentimentCard({ sentiment, confidence }) {
  const config = SENTIMENT_CONFIG[sentiment] || SENTIMENT_CONFIG["Neutral"];
  return (
    <div className="result-card" style={{ animationDelay: "0.15s" }}>
      <div className="result-card-accent" style={{ background: config.accent }} />
      <div className="result-label">
        <span>🧠</span> Sentiment
      </div>
      <div className="result-badge" style={{ background: `${config.accent}1a`, color: config.accent, borderColor: `${config.accent}4d` }}>
        <span>{config.emoji}</span>
        <span>{sentiment}</span>
      </div>
      <ConfidenceBar value={confidence} />
    </div>
  );
}

function SummaryCard({ summary }) {
  return (
    <div className="result-card summary" style={{ animationDelay: "0.20s" }}>
      <div className="result-card-accent" style={{ background: "linear-gradient(90deg, #7c5cfc, #4b9eff)" }} />
      <div className="result-label">
        <span>📝</span> Extractive Summary
        <span style={{
          marginLeft: "auto",
          background: "rgba(124,92,252,0.12)",
          color: "#7c5cfc",
          padding: "2px 8px",
          borderRadius: "100px",
          fontSize: "10px",
          fontWeight: "700",
          letterSpacing: "0.06em",
        }}>NLP • No LLM</span>
      </div>
      <div className="summary-text">{summary}</div>
    </div>
  );
}

function IntentCard({ intent, method }) {
  const emoji = INTENT_EMOJIS[intent] || "💬";
  return (
    <div className="result-card" style={{ animationDelay: "0.25s" }}>
      <div className="result-card-accent" style={{ background: "#fb923c" }} />
      <div className="result-label">
        <span>💬</span> Suggested Reply Intent
      </div>
      <div className="intent-badge">
        <span>{emoji}</span>
        <span>{intent}</span>
      </div>
      <div className="intent-method">via {method}</div>
    </div>
  );
}

export default function ResultCards({ results }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    const text = `📧 Email Analysis Results
━━━━━━━━━━━━━━━━━━━━━━
🗂️  Category:     ${results.category} (${Math.round(results.category_confidence * 100)}% confidence)
⚡  Priority:     ${results.priority} (${Math.round(results.priority_confidence * 100)}% confidence)
🧠  Sentiment:    ${results.sentiment} (${Math.round(results.sentiment_confidence * 100)}% confidence)
💬  Reply Intent: ${results.reply_intent}
📝  Summary:
${results.summary}`;

    navigator.clipboard.writeText(text).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    });
  };

  return (
    <section className="results-section">
      <div className="results-header">
        <h2 className="results-title">📊 Analysis Results</h2>
        <button
          id="copy-results-btn"
          className={`btn-copy ${copied ? "copied" : ""}`}
          onClick={handleCopy}
        >
          <span>{copied ? "✅" : "📋"}</span>
          <span>{copied ? "Copied!" : "Copy Results"}</span>
        </button>
      </div>

      <div className="results-grid">
        <CategoryCard  category={results.category}   confidence={results.category_confidence} />
        <PriorityCard  priority={results.priority}   confidence={results.priority_confidence} />
        <SentimentCard sentiment={results.sentiment} confidence={results.sentiment_confidence} />
        <IntentCard    intent={results.reply_intent} method={results.intent_method} />
        <SummaryCard   summary={results.summary} />
      </div>
    </section>
  );
}
