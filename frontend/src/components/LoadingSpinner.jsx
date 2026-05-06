/**
 * LoadingSpinner.jsx — Shimmer skeleton using new CSS classes.
 */

function SkeletonCard({ delay = "0s", wide = false }) {
  return (
    <div className={`result-card ${wide ? "wide" : ""}`} style={{ animationDelay: delay, minHeight: wide ? "130px" : "115px" }}>
      <div className="skeleton" style={{ width: "35%", height: "10px", marginBottom: "14px" }} />
      <div className="skeleton" style={{ width: "55%", height: "26px", borderRadius: "100px", marginBottom: "14px" }} />
      <div className="skeleton" style={{ width: "100%", height: "3px" }} />
      <div className="skeleton" style={{ width: "28%", height: "9px", marginTop: "5px" }} />
    </div>
  );
}

export default function LoadingSpinner() {
  return (
    <section className="results-section">
      <div className="results-header">
        <div className="skeleton" style={{ width: "180px", height: "26px", borderRadius: "8px" }} />
        <div className="skeleton" style={{ width: "110px", height: "34px", borderRadius: "8px" }} />
      </div>
      <div className="results-grid">
        <SkeletonCard delay="0.04s" />
        <SkeletonCard delay="0.08s" />
        <SkeletonCard delay="0.12s" />
        <SkeletonCard delay="0.16s" />
        <SkeletonCard delay="0.20s" wide />
      </div>
    </section>
  );
}
