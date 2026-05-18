import React, { useState } from "react"

export default function PainThemeCard({ theme }) {
  const [showQuotes, setShowQuotes] = useState(false)
  const severityClass = theme.severity?.toLowerCase() || "medium"
  
  const getSeverityBadgeColor = (sev) => {
    switch (sev) {
      case "high": return "badge-red"
      case "medium": return "badge-orange"
      case "low": return "badge-yellow"
      default: return "badge-blue"
    }
  }

  const getSourceIcon = (src) => {
    switch (src?.toLowerCase()) {
      case "reddit": return "🤖 reddit"
      case "hackernews": return "⚡ hacker news"
      case "trustpilot": return "⭐️ trustpilot"
      case "trends":
      case "google_trends": return "📈 trends"
      default: return "📱 live feed"
    }
  }
  
  return (
    <div className={`theme-card glassmorphic severity-border-${severityClass} animate-fade-in`}>
      <div className="theme-card-header">
        <div className="theme-meta">
          <span className={`badge ${getSeverityBadgeColor(severityClass)}`}>
            {theme.severity?.toUpperCase()} SEVERITY
          </span>
          <span className="theme-source-badge font-accent">
            dominant source: {getSourceIcon(theme.dominant_source)}
          </span>
        </div>
        <div className="theme-count-badge">
          <span className="theme-count-num font-accent">{theme.complaint_count}</span>
          <span className="theme-count-lbl">complaints</span>
        </div>
      </div>
      
      <h3 className="theme-title">{theme.title}</h3>
      <p className="theme-description">{theme.description}</p>
      
      {/* Sample Quotes Tray */}
      {theme.sample_complaints && theme.sample_complaints.length > 0 && (
        <div className="theme-quotes-tray">
          <button 
            onClick={() => setShowQuotes(!showQuotes)} 
            className="quotes-toggle-btn"
          >
            {showQuotes ? "Hide Representative Complaints ▴" : "Show Representative Complaints ▾"}
          </button>
          
          {showQuotes && (
            <div className="quotes-list animate-slide-down">
              {theme.sample_complaints.map((quote, idx) => (
                <div key={idx} className="quote-item">
                  <span className="quote-mark">“</span>
                  <p className="quote-text">{quote}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
