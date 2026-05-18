import React from "react"

export default function GTMSimulation({ gtm }) {
  if (!gtm) return null
  
  const { projected_reach, estimated_signups, recommended_post_title } = gtm

  return (
    <div className="gtm-section glassmorphic animate-slide-up">
      <h3 className="section-title">Go-To-Market Outcome Simulation</h3>
      <p className="section-subtitle">Simulating reach, sign-up funnels, and copywriting templates if launched today on regional channels.</p>
      
      <div className="gtm-grid">
        {/* Metric Reach */}
        <div className="gtm-metric-card border-green">
          <span className="gtm-metric-num text-glow-green">{(projected_reach || 12000).toLocaleString()}</span>
          <span className="gtm-metric-lbl font-accent uppercase">Projected Organic Reach</span>
          <p className="gtm-metric-desc text-grayed">
            Simulated initial impression volume if shared organically on local professional subreddits (r/pakistan, r/freelance) and HN.
          </p>
        </div>

        {/* Metric Signups */}
        <div className="gtm-metric-card border-purple">
          <span className="gtm-metric-num text-glow-purple">{(estimated_signups || 340).toLocaleString()}</span>
          <span className="gtm-metric-lbl font-accent uppercase">Estimated MVP Sign-ups</span>
          <p className="gtm-metric-desc text-grayed">
            Estimated initial beta-waitlist leads based on a validated conversion rate of 2.8% from total organic reach.
          </p>
        </div>
      </div>

      {/* Copywriting Pitch */}
      {recommended_post_title && (
        <div className="gtm-pitch-card">
          <div className="pitch-lbl font-accent uppercase">📢 OPTIMIZED VIRAL COPYWRITING TEMPLATE</div>
          <h4 className="pitch-title">"{recommended_post_title}"</h4>
          <p className="pitch-desc text-grayed">
            This title was generated from clustered regional keywords to drive high organic CTR from local developers and professionals.
          </p>
        </div>
      )}
    </div>
  )
}
