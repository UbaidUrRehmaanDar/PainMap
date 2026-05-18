import React from "react"

export default function FilterSummary({ summary }) {
  if (!summary) return null

  return (
    <div className="filter-summary-card glassmorphic animate-fade-in">
      <div className="filter-summary-content">
        <span className="summary-icon">🧹</span>
        <div className="summary-text-block">
          <span className="summary-lbl font-accent uppercase">Analyst Agent Data Purge</span>
          <h4 className="summary-value font-accent">{summary}</h4>
        </div>
      </div>
      <div className="summary-indicator">
        <span className="pulse-dot green"></span>
        <span className="indicator-text font-accent text-success uppercase">High Signal Secured</span>
      </div>
    </div>
  )
}
