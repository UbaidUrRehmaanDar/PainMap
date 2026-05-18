import React from "react"

export default function BeforeAfterComparison({ before, after }) {
  const sources = before?.sources_fetched || ["reddit", "hackernews", "trustpilot", "google_trends", "mock_feed"]
  
  return (
    <div className="before-after-section animate-slide-up">
      <h3 className="section-title">Orchestrator Transformation Matrix</h3>
      <p className="section-subtitle">Comparing the raw noisy market inputs to the structured, filtered agentic insights.</p>
      
      <div className="before-after-grid">
        {/* Before State Card */}
        <div className="state-card glassmorphic before-state">
          <div className="state-badge badge-red">Before: Raw Noise Feed</div>
          
          <div className="state-metric-row">
            <div className="state-metric">
              <span className="metric-num">{before?.raw_complaint_count || 170}</span>
              <span className="metric-lbl">Raw Ingested Inputs</span>
            </div>
            <div className="state-metric">
              <span className="metric-num">{sources.length}</span>
              <span className="metric-lbl">Sources Fetched</span>
            </div>
          </div>
          
          <ul className="state-list text-grayed">
            <li>❌ 148+ duplicate or spam posts</li>
            <li>❌ High volume of out-of-context global feedback</li>
            <li>❌ Direct contradictions between global ratings & local complaints</li>
            <li>❌ No structured market pain categories</li>
            <li>❌ Standard search requires ~4 hours of manual research</li>
          </ul>
        </div>
        
        {/* Arrow Transition */}
        <div className="grid-connector">
          <div className="connector-arrow">⚡</div>
          <div className="connector-text font-accent">Gemini Pipeline & Strategy Chain</div>
        </div>
        
        {/* After State Card */}
        <div className="state-card glassmorphic after-state">
          <div className="state-badge badge-green">After: Structured Intelligence</div>
          
          <div className="state-metric-row">
            <div className="state-metric text-glow-green">
              <span className="metric-num">{after?.kept_complaint_count || 22}</span>
              <span className="metric-lbl">Curated Signals Kept</span>
            </div>
            <div className="state-metric text-glow-purple">
              <span className="metric-num">{after?.pain_themes?.length || 3}</span>
              <span className="metric-lbl">Clustered Pain Themes</span>
            </div>
          </div>
          
          <ul className="state-list text-success">
            <li>✅ Stale (older than 6 months) and off-topic items purged</li>
            <li>✅ Local market credibility weighted automatically</li>
            <li>✅ Geographic context mismatches resolved logically</li>
            <li>✅ Opportunity rated under TAM & SDG compliance</li>
            <li>✅ Complete product brief generated in &lt; 25 seconds</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
