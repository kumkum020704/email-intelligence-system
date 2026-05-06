/**
 * App.jsx — Root component, professional layout with topbar + hero + footer.
 */
import { useState, useEffect } from "react";
import "./index.css";
import EmailForm from "./components/EmailForm";
import ResultCards from "./components/ResultCards";
import LoadingSpinner from "./components/LoadingSpinner";
import { analyzeEmail, checkHealth } from "./api/emailApi";

export default function App() {
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError]     = useState("");
  const [health, setHealth]   = useState(null);

  useEffect(() => {
    checkHealth().then(setHealth).catch(() => setHealth(false));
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

  const modelsReady = health && health.models_loaded;

  return (
    <>
      {/* ── Topbar ── */}
      <nav>
        <div className="topbar">
          <div className="topbar-logo">
            <div className="topbar-logo-icon">🧠</div>
            EmailIQ <span>/ ML Intelligence</span>
          </div>
          <div className="topbar-pill">
            {modelsReady ? "Models Ready" : health === false ? "Backend Offline" : "Connecting…"}
          </div>
        </div>
      </nav>

      {/* ── Hero ── */}
      <div className="page-wrapper">
        <header className="hero">
          <div className="hero-eyebrow">
            <span />  ML-Powered · No LLM APIs · 100% Local  <span />
          </div>
          <h1 className="hero-title">
            Understand Every Email<br />
            <span className="grad-text">Instantly &amp; Intelligently</span>
          </h1>
          <p className="hero-sub">
            Classify, prioritize, summarize and detect reply intent using
            scikit-learn — no OpenAI, no Gemini, no external APIs.
          </p>
          <div className="hero-tags">
            {["TF-IDF", "Logistic Regression", "Naive Bayes", "NLTK", "FastAPI", "Rule-Based NLP"].map(t => (
              <span className="tag" key={t}>{t}</span>
            ))}
          </div>
        </header>

        {/* ── Status ── */}
        {health !== null && (
          <div className={`status-bar ${modelsReady ? "ok" : "error"}`} role="status">
            <div className="status-dot" />
            {modelsReady
              ? "Backend connected — all models loaded and ready"
              : health && !modelsReady
              ? "Backend connected — models not trained yet. Run: python train_model.py"
              : "Cannot reach backend — make sure FastAPI is running on port 8000"}
          </div>
        )}

        {/* ── Form ── */}
        <EmailForm onAnalyze={handleAnalyze} loading={loading} error={error} />

        {/* ── Loading ── */}
        {loading && <LoadingSpinner />}

        {/* ── Results ── */}
        {!loading && results && <ResultCards results={results} />}
      </div>

      {/* ── Footer ── */}
      <footer className="app-footer">
        <div className="footer-left">
          Built with <strong>FastAPI</strong> · <strong>scikit-learn</strong> · <strong>React</strong> · <strong>NLTK</strong>
        </div>
        <div className="footer-right">
          {["Python 3", "scikit-learn", "FastAPI", "Vite"].map(t => (
            <span className="footer-tag" key={t}>{t}</span>
          ))}
        </div>
      </footer>
    </>
  );
}
