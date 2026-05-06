/**
 * LoadingSpinner.jsx
 * ------------------
 * Full-section skeleton loader shown while the API call is in progress.
 */

function SkeletonCard({ delay = "0s", wide = false }) {
  return (
    <div
      className="result-card"
      style={{
        animationDelay: delay,
        gridColumn: wide ? "1 / -1" : "auto",
        minHeight: wide ? "140px" : "120px",
      }}
    >
      <div className="skeleton" style={{ width: "40%", height: "12px", marginBottom: "16px" }} />
      <div className="skeleton" style={{ width: "60%", height: "28px", borderRadius: "100px", marginBottom: "12px" }} />
      <div className="skeleton" style={{ width: "100%", height: "4px" }} />
      <div className="skeleton" style={{ width: "30%", height: "10px", marginTop: "6px" }} />
    </div>
  );
}

export default function LoadingSpinner() {
  return (
    <section className="results-section">
      <div className="results-header">
        <div className="skeleton" style={{ width: "200px", height: "28px" }} />
        <div className="skeleton" style={{ width: "120px", height: "36px", borderRadius: "8px" }} />
      </div>
      <div className="results-grid">
        <SkeletonCard delay="0.05s" />
        <SkeletonCard delay="0.10s" />
        <SkeletonCard delay="0.15s" />
        <SkeletonCard delay="0.20s" />
        <SkeletonCard delay="0.25s" wide />
      </div>
    </section>
  );
}
