import React from "react"

export default function OpportunityScore({ score, breakdown, sdgLabel }) {
  const getScoreColor = (s) => {
    if (s >= 7.5) return "text-success border-success"
    if (s >= 5.0) return "text-orange border-orange"
    return "text-danger border-danger"
  }

  const numScore = Number(score) || 0

  return (
    <div className="opportunity-section glassmorphic animate-slide-up">
      <h3 className="section-title">Market Validation Matrix</h3>
      <p className="section-subtitle">Evaluating opportunity feasibility under strict local market and regulatory constraints.</p>
      
      <div className="opportunity-grid">
        {/* Main Dial */}
        <div className="main-dial-card">
          <div className="dial-container">
            <svg viewBox="0 0 36 36" className="circular-chart">
              <path className="circle-bg"
                d="M18 2.0845
                  a 15.9155 15.9155 0 0 1 0 31.831
                  a 15.9155 15.9155 0 0 1 0 -31.831"
              />
              <path className="circle"
                strokeDasharray={`${numScore * 10}, 100`}
                d="M18 2.0845
                  a 15.9155 15.9155 0 0 1 0 31.831
                  a 15.9155 15.9155 0 0 1 0 -31.831"
              />
            </svg>
            <div className="dial-content">
              <span className="dial-number">{numScore.toFixed(1)}</span>
              <span className="dial-label uppercase font-accent">OPPORTUNITY SCORE</span>
            </div>
          </div>
          
          <div className="dial-status-text font-accent">
            {numScore >= 7.0 
              ? "🚀 Highly Investable Product Opportunity" 
              : numScore >= 5.0 
                ? "⚠️ Viable opportunity with moderate constraints" 
                : "❌ Not Recommended for Development — Pivot"}
          </div>
        </div>

        {/* Meters Breakdown */}
        <div className="meters-breakdown">
          {/* TAM Score */}
          <div className="meter-item">
            <div className="meter-label">
              <span>TAM Potential</span>
              <span className="font-accent">{Number(breakdown?.tam_score || 0).toFixed(1)}/10</span>
            </div>
            <div className="meter-bar-bg">
              <div className="meter-barfill fill-green" style={{ width: `${Number(breakdown?.tam_score || 0) * 10}%` }}></div>
            </div>
            <span className="meter-desc text-grayed">Determined by complaint density and regional target audience size.</span>
          </div>

          {/* Competition Score */}
          <div className="meter-item">
            <div className="meter-label">
              <span>Market Gap (Low Competition)</span>
              <span className="font-accent">{Number(breakdown?.competition_score || 0).toFixed(1)}/10</span>
            </div>
            <div className="meter-bar-bg">
              <div className="meter-barfill fill-purple" style={{ width: `${Number(breakdown?.competition_score || 0) * 10}%` }}></div>
            </div>
            <span className="meter-desc text-grayed">High scores reflect missing features in current market alternatives.</span>
          </div>

          {/* SDG Alignment Score */}
          <div className="meter-item">
            <div className="meter-label">
              <span>UN SDG Alignment</span>
              <span className="font-accent">{Number(breakdown?.sdg_alignment_score || 0).toFixed(1)}/10</span>
            </div>
            <div className="meter-bar-bg">
              <div className="meter-barfill fill-blue" style={{ width: `${Number(breakdown?.sdg_alignment_score || 0) * 10}%` }}></div>
            </div>
            <span className="meter-desc text-glow-blue font-accent">
              Matches: {sdgLabel || "SDG 8 — Decent Work & Economic Growth"}
            </span>
          </div>

          {/* Feasibility Score */}
          <div className="meter-item">
            <div className="meter-label">
              <span>Technical Feasibility</span>
              <span className="font-accent">{Number(breakdown?.feasibility_score || 0).toFixed(1)}/10</span>
            </div>
            <div className="meter-bar-bg">
              <div className="meter-barfill fill-orange" style={{ width: `${Number(breakdown?.feasibility_score || 0) * 10}%` }}></div>
            </div>
            <span className="meter-desc text-grayed">Scores complexity of regional integrations like local payment rails.</span>
          </div>
        </div>
      </div>
    </div>
  )
}
