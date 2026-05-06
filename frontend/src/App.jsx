/**
 * App.jsx
 * -------
 * Root component for the Email Intelligence System frontend.
 * Manages global state: results, loading, error, and backend health.
 */

import { useState, useEffect } from "react";
import "./index.css";
import EmailForm from "./components/EmailForm";
import ResultCards from "./components/ResultCards";
import LoadingSpinner from "./components/LoadingSpinner";
import { analyzeEmail, checkHealth } from "./api/emailApi";

export default function App() {
  const [results, setResults]   = useState(null);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState("");
  const [health, setHealth]     = useState(null); // null=checking, true=ok, false=down

  // Check backend health on mount
  useEffect(() => {
    checkHealth()
      .then((h) => setHealth(h))
      .catch(() => setHealth(false));
  }, []);

  const handleAnalyze = async (subject, body) => {
    setLoading(true);
    setError("");
    setResults(null);
    try {
      const data = await analyzeEmail(subject, body);
      setResults(data);
    } catch (err) {
      setError(err.message || "Failed to connect to the backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div id="app-root">
      <div className="app-wrapper">

        {/* ── Header ── */}
        <header className="app-header">
          <div className="header-badge">
            <span>🤖</span>
            ML-Powered • No LLM
          </div>
          <h1 className="header-title">
            Email <span>Intelligence</span> System
          </h1>
          <p className="header-subtitle">
            Classify, prioritize, and summarize emails using traditional NLP &amp; Machine Learning.
            Built with scikit-learn — no OpenAI, no Gemini, no Claude.
          </p>
          <div className="header-tags">
            {["TF-IDF", "Logistic Regression", "Naive Bayes", "Random Forest", "NLTK", "FastAPI"].map(t => (
              <span className="tag" key={t}>{t}</span>
            ))}
          </div>
        </header>

        {/* ── Backend Status Banner ── */}
        {health !== null && (
          <div className={`status-banner ${health && health.models_loaded ? "ready" : "error"}`} role="status">
            <div className="status-dot" />
            {health && health.models_loaded
              ? "✅ Backend connected — Models loaded and ready"
              : health && !health.models_loaded
              ? "⚠️ Backend connected — Models not trained yet. Run: py -3 train_model.py"
              : "❌ Cannot reach backend — Make sure FastAPI is running on port 8000"
            }
          </div>
        )}

        {/* ── Input Form ── */}
        <EmailForm
          onAnalyze={handleAnalyze}
          loading={loading}
          error={error}
        />

        {/* ── Loading Skeleton ── */}
        {loading && <LoadingSpinner />}

        {/* ── Results ── */}
        {!loading && results && <ResultCards results={results} />}

      </div>

      {/* ── Footer ── */}
      <footer className="app-footer">
        <div className="app-wrapper" style={{ padding: "0 24px" }}>
          <p>
            Built with <strong>FastAPI</strong> · <strong>scikit-learn</strong> · <strong>React</strong> ·{" "}
            <strong>NLTK</strong> — 100% local, no external AI APIs.
          </p>
        </div>
      </footer>
    </div>
  );
}
