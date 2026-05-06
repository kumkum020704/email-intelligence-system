/**
 * EmailForm.jsx
 * -------------
 * The main input form: email subject + body textareas and the analyze button.
 * Props:
 *   onAnalyze(subject, body) - called when the user submits
 *   loading                  - boolean, shows spinner when true
 *   error                    - error string to display below the form
 */

import { useState } from "react";

const SAMPLE_EMAIL = {
  subject: "Issue with my order ORD-4591",
  body: `Hello support team,

I placed an order last week (ORD-4591) and it has still not arrived. The tracking page shows the package has been stuck at the warehouse for 3 days now.

This is very frustrating as I needed the items urgently for an event this weekend. I have tried calling the courier but they said I need to contact the merchant.

Could you please look into this immediately and provide an update? I would also like to know if a replacement or refund is possible if the package is lost.

Thank you for your help.`,
};

export default function EmailForm({ onAnalyze, loading, error }) {
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!subject.trim() && !body.trim()) return;
    onAnalyze(subject.trim(), body.trim());
  };

  const loadSample = () => {
    setSubject(SAMPLE_EMAIL.subject);
    setBody(SAMPLE_EMAIL.body);
  };

  const clearForm = () => {
    setSubject("");
    setBody("");
  };

  const isReady = (subject.trim() || body.trim()) && !loading;

  return (
    <section className="form-section">
      <div className="card">
        {/* Card top row */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "24px" }}>
          <h2 className="card-title" style={{ margin: 0 }}>
            <span className="card-title-icon">✉️</span>
            Email Input
          </h2>
          <div style={{ display: "flex", gap: "8px" }}>
            <button
              type="button"
              onClick={loadSample}
              style={{
                padding: "6px 14px",
                background: "rgba(124,92,252,0.12)",
                border: "1px solid rgba(124,92,252,0.3)",
                borderRadius: "8px",
                color: "#7c5cfc",
                fontSize: "12px",
                fontWeight: "600",
                cursor: "pointer",
                fontFamily: "Inter, sans-serif",
              }}
            >
              Try Sample
            </button>
            <button
              type="button"
              onClick={clearForm}
              style={{
                padding: "6px 14px",
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.08)",
                borderRadius: "8px",
                color: "#9898b8",
                fontSize: "12px",
                fontWeight: "600",
                cursor: "pointer",
                fontFamily: "Inter, sans-serif",
              }}
            >
              Clear
            </button>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="form-grid">
          {/* Subject field */}
          <div className="field-group">
            <label className="field-label" htmlFor="email-subject">
              📌 Subject Line
            </label>
            <input
              id="email-subject"
              type="text"
              className="field-input"
              placeholder="e.g. Issue with my order, Meeting tomorrow, 50% sale..."
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              disabled={loading}
            />
          </div>

          {/* Body field */}
          <div className="field-group">
            <label className="field-label" htmlFor="email-body">
              📄 Email Body
            </label>
            <textarea
              id="email-body"
              className="field-textarea"
              placeholder="Paste the full email body here..."
              value={body}
              onChange={(e) => setBody(e.target.value)}
              disabled={loading}
              rows={8}
            />
          </div>

          {/* Error message */}
          {error && (
            <div className="error-box" role="alert">
              <span style={{ flexShrink: 0 }}>⚠️</span>
              <div>
                <strong>Error: </strong>{error}
                {error.includes("Models not trained") && (
                  <div style={{ marginTop: "6px", fontSize: "12px", opacity: 0.8 }}>
                    Run: <code style={{ fontFamily: "JetBrains Mono, monospace" }}>py -3 train_model.py</code> in the backend folder
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Submit button */}
          <button
            id="analyze-btn"
            type="submit"
            className="btn-analyze"
            disabled={!isReady}
          >
            {loading ? (
              <>
                <span className="spinner-sm" />
                Analyzing email...
              </>
            ) : (
              <>
                <span>⚡</span>
                Analyze Email
              </>
            )}
          </button>
        </form>
      </div>
    </section>
  );
}
