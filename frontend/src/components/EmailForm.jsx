/**
 * EmailForm.jsx — Professional input form with character count and sample emails.
 */
import { useState } from "react";

const SAMPLES = [
  {
    label: "Interview",
    subject: "Interview slot confirmation – May 8",
    body: "Are you available for the interview on May 8 from 9:00 to 9:45 AM IST? Please confirm your availability by tomorrow morning.",
  },
  {
    label: "Support Issue",
    subject: "Issue with my order ORD-4591",
    body: `Hello support team,\n\nI placed an order last week (ORD-4591) and it has still not arrived. The tracking page shows the package has been stuck at the warehouse for 3 days now.\n\nThis is very frustrating as I needed the items urgently for an event this weekend. Could you please look into this immediately and provide an update? I would also like to know if a replacement or refund is possible.\n\nThank you.`,
  },
  {
    label: "Deadline",
    subject: "Project Alpha deadline update",
    body: "Hi team, the deadline for Alpha is approaching fast. We need to finalize all deliverables by end of week. Please ensure all tasks are documented and let me know if you need support. Reply by EOD today.",
  },
];

export default function EmailForm({ onAnalyze, loading, error }) {
  const [subject, setSubject] = useState("");
  const [body, setBody]       = useState("");
  const [sampleIdx, setSampleIdx] = useState(0);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!subject.trim() && !body.trim()) return;
    onAnalyze(subject.trim(), body.trim());
  };

  const loadSample = () => {
    const s = SAMPLES[sampleIdx % SAMPLES.length];
    setSubject(s.subject);
    setBody(s.body);
    setSampleIdx(i => i + 1);
  };

  const clearForm = () => { setSubject(""); setBody(""); };

  const isReady = (subject.trim() || body.trim()) && !loading;

  return (
    <section className="form-section">
      <div className="glass-card">

        {/* Header row */}
        <div className="form-header">
          <div className="form-title">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>
            </svg>
            Email Input
          </div>
          <div className="form-actions">
            <button type="button" onClick={loadSample} className="btn-sm primary">
              ✦ Try Sample {sampleIdx > 0 ? `(${SAMPLES[(sampleIdx) % SAMPLES.length].label})` : ""}
            </button>
            <button type="button" onClick={clearForm} className="btn-sm ghost">Clear</button>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="form-grid">

          {/* Subject */}
          <div className="field-wrap">
            <label className="field-label" htmlFor="email-subject">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M7 7h10M7 12h5"/><rect x="3" y="3" width="18" height="18" rx="2"/></svg>
              Subject Line
            </label>
            <input
              id="email-subject"
              type="text"
              className="field-input"
              placeholder="e.g. Interview on May 8, Urgent: order not arrived…"
              value={subject}
              onChange={e => setSubject(e.target.value)}
              disabled={loading}
            />
          </div>

          {/* Body */}
          <div className="field-wrap">
            <label className="field-label" htmlFor="email-body">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/></svg>
              Email Body
            </label>
            <textarea
              id="email-body"
              className="field-textarea"
              placeholder="Paste the full email body here…"
              value={body}
              onChange={e => setBody(e.target.value)}
              disabled={loading}
              rows={8}
            />
            <div className="field-hint">{body.length > 0 ? `${body.split(/\s+/).filter(Boolean).length} words` : "Paste email content above"}</div>
          </div>

          {/* Error */}
          {error && (
            <div className="error-box" role="alert">
              <span style={{ flexShrink: 0 }}>⚠️</span>
              <div>
                <strong>Error: </strong>{error}
                {error.includes("Models not trained") && (
                  <div style={{ marginTop: "6px", fontSize: "12px", opacity: 0.8 }}>
                    Run <code>python train_model.py</code> in the backend folder.
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Submit */}
          <button id="analyze-btn" type="submit" className="btn-analyze" disabled={!isReady}>
            {loading ? (
              <><span className="spinner-sm" /> Analyzing email…</>
            ) : (
              <>
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="m13 2-3 7h7l-3 7"/><path d="M5 12H2M22 12h-3M12 5V2M12 22v-3"/></svg>
                Analyze Email
              </>
            )}
          </button>
        </form>
      </div>
    </section>
  );
}
