import React from "react"

export default function ProductBrief({ brief }) {
  if (!brief || brief.skipped || brief.reason) {
    return (
      <div className="brief-section glassmorphic skipped animate-fade-in">
        <h3 className="section-title">Product Specification Brief</h3>
        <p className="resolution-text">
          ⚠️ Opportunity score was below the minimum 5.0 threshold required to generate an investable brief. Standard recommendation is to pivot to an adjacent market domain.
        </p>
      </div>
    )
  }

  const {
    name,
    tagline,
    problem,
    persona,
    core_features,
    tech_stack,
    mvp_timeline,
    sdg_badge
  } = brief

  const downloadMarkdownBrief = () => {
    const markdownContent = `# Product Brief: ${name}
## ${tagline}

**UN SDG Alignment:** ${sdg_badge}

### 1. Market Problem
${problem}

### 2. Target User Persona
${persona}

### 3. Core MVP Feature Spec
${core_features ? core_features.map((f, i) => `${i + 1}. ${f}`).join("\n") : ""}

### 4. Recommended Technology Stack
${tech_stack}

### 5. Estimated MVP Development Timeline
${mvp_timeline}

---
*Brief generated autonomously by PainMap Orchestration Chain on ${new Date().toLocaleDateString()}*
`
    const blob = new Blob([markdownContent], { type: "text/markdown;charset=utf-8;" })
    const url = URL.createObjectURL(blob)
    const link = document.createElement("a")
    link.href = url
    link.setAttribute("download", `${name.toLowerCase().replace(/\s+/g, "_")}_product_brief.md`)
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  return (
    <div className="brief-section glassmorphic animate-slide-up">
      <div className="brief-header-row">
        <div>
          <span className="badge badge-purple uppercase">INVESTABLE PRODUCT BRIEF</span>
          <h3 className="brief-title text-glow-purple">{name}</h3>
          <p className="brief-tagline">"{tagline}"</p>
        </div>
        <button 
          onClick={downloadMarkdownBrief} 
          className="download-brief-btn font-accent"
        >
          📥 Download Markdown
        </button>
      </div>

      <div className="brief-body-grid">
        {/* Core Specs */}
        <div className="brief-main-specs">
          <div className="spec-card">
            <h4 className="spec-card-lbl uppercase font-accent">The Core Pain Problem</h4>
            <p className="spec-card-val">{problem}</p>
          </div>
          
          <div className="spec-card">
            <h4 className="spec-card-lbl uppercase font-accent">Primary Target User Persona</h4>
            <p className="spec-card-val">{persona}</p>
          </div>
        </div>

        {/* Features list */}
        <div className="brief-features-list-card">
          <h4 className="spec-card-lbl uppercase font-accent">Core MVP Feature Set</h4>
          <ul className="brief-features-list">
            {core_features && core_features.map((feat, idx) => (
              <li key={idx}>
                <span className="feature-num font-accent">{idx + 1}</span>
                <span className="feature-text">{feat}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Tech specs bar */}
      <div className="brief-footer-specs-bar">
        <div className="footer-spec-item">
          <span className="footer-lbl font-accent uppercase">Technology Stack</span>
          <span className="footer-val">{tech_stack}</span>
        </div>
        <div className="footer-spec-item">
          <span className="footer-lbl font-accent uppercase">MVP Timeline</span>
          <span className="footer-val text-glow-green">{mvp_timeline}</span>
        </div>
        <div className="footer-spec-item">
          <span className="footer-lbl font-accent uppercase">Funding Eligibility</span>
          <span className="footer-val text-glow-blue">{sdg_badge}</span>
        </div>
      </div>
    </div>
  )
}
