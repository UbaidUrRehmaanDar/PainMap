import React from "react"

export default function ContradictionCard({ contradiction }) {
  if (!contradiction || !contradiction.detected) {
    return (
      <div className="contradiction-section glassmorphic no-conflict animate-fade-in">
        <h3 className="section-title">Market Signal Coherence</h3>
        <p className="resolution-text">
          No conflicting data detected across platforms. Reddit local discussions, Trustpilot competitor reviews, and Google Trends volume match harmoniously. A straight path to standard implementation is open.
        </p>
      </div>
    )
  }

  const {
    statement_a,
    statement_b,
    source_a,
    source_b,
    credibility_a,
    credibility_b,
    resolution,
    resolution_type
  } = contradiction

  return (
    <div className="contradiction-section glassmorphic animate-slide-up">
      <div className="contradiction-header">
        <span className="alert-marker">⚠️</span>
        <div>
          <h3 className="contradiction-section-title">Contradiction Detected</h3>
          <p className="contradiction-section-subtitle">
            Google Antigravity flagged diametrically opposing market signals between sources.
          </p>
        </div>
      </div>

      <div className="contradiction-split-row">
        {/* Source A Card */}
        <div className="contradiction-source-card source-a">
          <div className="source-meta">
            <span className="source-label uppercase font-accent">{source_a || "Reddit PK"}</span>
            <span className="credibility-badge badge-green">
              Credibility: {(credibility_a * 10).toFixed(1)}/10
            </span>
          </div>
          <p className="statement-text">"{statement_a}"</p>
          <div className="credibility-bar-container">
            <div 
              className="credibility-bar fill-green" 
              style={{ width: `${credibility_a * 100}%` }}
            ></div>
          </div>
        </div>

        {/* VS Divider */}
        <div className="vs-divider font-accent">VS</div>

        {/* Source B Card */}
        <div className="contradiction-source-card source-b">
          <div className="source-meta">
            <span className="source-label uppercase font-accent">{source_b || "Trustpilot Global"}</span>
            <span className="credibility-badge badge-red">
              Credibility: {(credibility_b * 10).toFixed(1)}/10
            </span>
          </div>
          <p className="statement-text">"{statement_b}"</p>
          <div className="credibility-bar-container">
            <div 
              className="credibility-bar fill-red" 
              style={{ width: `${credibility_b * 100}%` }}
            ></div>
          </div>
        </div>
      </div>

      {/* Resolution Path */}
      <div className="resolution-card">
        <div className="resolution-badge badge-purple uppercase">
          Resolved: {resolution_type?.replace("_", " ") || "geographic gap"}
        </div>
        <h4 className="resolution-title">Resolution Path Explanation</h4>
        <p className="resolution-description">{resolution}</p>
        <div className="resolution-highlight font-accent">
          💡 Verdict: The local market represents a massive unserved product opportunity due to localization gaps.
        </div>
      </div>
    </div>
  )
}
