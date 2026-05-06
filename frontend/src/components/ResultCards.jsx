/**
 * ResultCards.jsx — Professional result display with 5 cards.
 */
import { useState } from "react";

/* ── Config maps ── */
const CAT = {
  Work:        { emoji: "💼", color: "#4b9eff" },
  Personal:    { emoji: "👤", color: "#fbbf24" },
  Promotional: { emoji: "🏷️", color: "#7c5cfc" },
  Spam:        { emoji: "🚫", color: "#f87171" },
  Support:     { emoji: "🎧", color: "#00d4ff" },
};
const URGENCY = {
  Urgent:     { emoji: "🔴", color: "#f87171" },
  "Not Urgent": { emoji: "🟢", color: "#22d3a5" },
};
const IMPORTANCE = {
  Important: { emoji: "⭐", color: "#fbbf24" },
  Normal:    { emoji: "○", color: "#5a5a7a" },
};
const LEVEL = {
  High:   { emoji: "▲", color: "#f87171" },
  Medium: { emoji: "◆", color: "#fb923c" },
  Low:    { emoji: "▼", color: "#22d3a5" },
};
const SENTIMENT = {
  Positive: { emoji: "😊", color: "#22d3a5" },
  Neutral:  { emoji: "😐", color: "#6b6b8a" },
  Negative: { emoji: "😞", color: "#f87171" },
};
const INTENT = {
  "Availability Confirmation": { emoji: "📅", color: "#4b9eff" },
  "Information Submission":    { emoji: "📎", color: "#fbbf24" },
  "Answer Required":           { emoji: "❓", color: "#00d4ff" },
  "Confirmation Required":     { emoji: "✅", color: "#22d3a5" },
  "Follow-up":                 { emoji: "📬", color: "#7c5cfc" },
  "Thank You":                 { emoji: "🙌", color: "#22d3a5" },
  "Apology":                   { emoji: "🙏", color: "#fb923c" },
  "Rejection":                 { emoji: "❌", color: "#f87171" },
};

/* ── Reusable sub-components ── */
function CardLabel({ icon, children }) {
  return (
    <div className="card-label">
      {icon && <span>{icon}</span>}
      {children}
    </div>
  );
}

function Badge({ emoji, label, color }) {
  return (
    <div className="badge" style={{ background: `${color}18`, color, borderColor: `${color}40` }}>
      <span>{emoji}</span><span>{label}</span>
    </div>
  );
}

function ConfBar({ value }) {
  const pct = Math.round(value * 100);
  return (
    <div className="conf-wrap">
      <div className="conf-bar"><div className="conf-fill" style={{ width: `${pct}%` }} /></div>
      <div className="conf-text">Model confidence: {pct}%</div>
    </div>
  );
}

/* ── Individual cards ── */
function CategoryCard({ category, confidence }) {
  const c = CAT[category] || { emoji: "📧", color: "#6b6b8a" };
  return (
    <div className="result-card" style={{ animationDelay: "0.05s" }}>
      <div className="card-top-bar" style={{ background: c.color }} />
      <CardLabel icon="🗂️">Category</CardLabel>
      <Badge emoji={c.emoji} label={category} color={c.color} />
      <ConfBar value={confidence} />
    </div>
  );
}

function PriorityCard({ urgency, importance, priorityLevel, confidence }) {
  const u = URGENCY[urgency]         || URGENCY["Not Urgent"];
  const i = IMPORTANCE[importance]   || IMPORTANCE["Normal"];
  const l = LEVEL[priorityLevel]     || LEVEL["Low"];
  return (
    <div className="result-card" style={{ animationDelay: "0.10s" }}>
      <div className="card-top-bar" style={{ background: u.color }} />
      <CardLabel icon="⚡">Priority Analysis</CardLabel>
      <div className="priority-grid">
        <div className="priority-col">
          <div className="badge-sub-label">Urgency</div>
          <Badge emoji={u.emoji} label={urgency} color={u.color} />
        </div>
        <div className="priority-col">
          <div className="badge-sub-label">Importance</div>
          <Badge emoji={i.emoji} label={importance} color={i.color} />
        </div>
        <div className="priority-col">
          <div className="badge-sub-label">Level</div>
          <Badge emoji={l.emoji} label={priorityLevel} color={l.color} />
        </div>
      </div>
      <ConfBar value={confidence} />
    </div>
  );
}

function SentimentCard({ sentiment, confidence }) {
  const s = SENTIMENT[sentiment] || SENTIMENT["Neutral"];
  return (
    <div className="result-card" style={{ animationDelay: "0.15s" }}>
      <div className="card-top-bar" style={{ background: s.color }} />
      <CardLabel icon="🧠">Sentiment</CardLabel>
      <Badge emoji={s.emoji} label={sentiment} color={s.color} />
      <ConfBar value={confidence} />
    </div>
  );
}

function IntentCard({ intent, method }) {
  const cfg = INTENT[intent] || { emoji: "💬", color: "#7c5cfc" };
  return (
    <div className="result-card" style={{ animationDelay: "0.20s" }}>
      <div className="card-top-bar" style={{ background: cfg.color }} />
      <CardLabel icon="💬">Suggested Reply Intent</CardLabel>
      <div className="intent-pill" style={{ background: `${cfg.color}14`, borderColor: `${cfg.color}35`, color: cfg.color }}>
        <span>{cfg.emoji}</span><span>{intent}</span>
      </div>
      <div className="intent-method">via {method}</div>
    </div>
  );
}

function SummaryCard({ summary }) {
  const lines = summary.split("\n").filter(Boolean);
  const isBullet = lines.some(l => l.startsWith("•"));
  return (
    <div className="result-card wide" style={{ animationDelay: "0.25s" }}>
      <div className="card-top-bar" style={{ background: "linear-gradient(90deg,#7c5cfc,#4b9eff,#00d4ff)" }} />
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <CardLabel icon="📝">Smart Summary</CardLabel>
        <span className="summary-nlp-tag">NLP · No LLM</span>
      </div>
      {isBullet ? (
        <ul className="summary-bullets">
          {lines.map((l, i) => <li key={i}>{l.replace(/^•\s*/, "")}</li>)}
        </ul>
      ) : (
        <div className="summary-text">{summary}</div>
      )}
    </div>
  );
}

/* ── Main export ── */
export default function ResultCards({ results }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    const text =
`📧 EmailIQ — Analysis Results
━━━━━━━━━━━━━━━━━━━━━━━━
🗂️  Category:       ${results.category} (${Math.round(results.category_confidence * 100)}%)
🔴  Urgency:        ${results.urgency}
⭐  Importance:     ${results.importance}
▲   Priority Level: ${results.priority_level}
🧠  Sentiment:      ${results.sentiment} (${Math.round(results.sentiment_confidence * 100)}%)
💬  Reply Intent:   ${results.reply_intent}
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
        <div className="results-title">
          <div className="results-title-dot" />
          Analysis Results
        </div>
        <button id="copy-results-btn" className={`btn-copy ${copied ? "copied" : ""}`} onClick={handleCopy}>
          <span>{copied ? "✅" : "📋"}</span>
          <span>{copied ? "Copied!" : "Copy Results"}</span>
        </button>
      </div>

      <div className="results-grid">
        <CategoryCard  category={results.category}   confidence={results.category_confidence} />
        <PriorityCard
          urgency={results.urgency || results.priority}
          importance={results.importance || "Normal"}
          priorityLevel={results.priority_level || "Low"}
          confidence={results.priority_confidence}
        />
        <SentimentCard sentiment={results.sentiment} confidence={results.sentiment_confidence} />
        <IntentCard    intent={results.reply_intent} method={results.intent_method} />
        <SummaryCard   summary={results.summary} />
      </div>
    </section>
  );
}
