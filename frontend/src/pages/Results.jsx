import { useEffect, useState } from "react"
import { useNavigate } from "react-router-dom"
import FilterSummary from "../components/FilterSummary"
import BeforeAfterComparison from "../components/BeforeAfterComparison"
import PainThemeCard from "../components/PainThemeCard"
import ContradictionCard from "../components/ContradictionCard"
import OpportunityScore from "../components/OpportunityScore"
import ActionChainTimeline from "../components/ActionChainTimeline"
import ProductBrief from "../components/ProductBrief"
import GTMSimulation from "../components/GTMSimulation"
import MonitoringPlan from "../components/MonitoringPlan"
import RedditSources from "../components/RedditSources"

export default function Results() {
  const [data, setData] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    const raw = sessionStorage.getItem("painmap_result")
    if (raw) {
      setData(JSON.parse(raw))
    } else {
      // Direct access protection: bounce back to home search if no session state exists
      navigate("/")
    }
  }, [navigate])

  if (!data) {
    return (
      <div className="results-loading-screen">
        <div className="pulse-loader"></div>
        <div className="loader-status">Compiling Dashboard...</div>
      </div>
    )
  }

  const {
    domain,
    run_id,
    latency_ms,
    cost_usd,
    filter_summary,
    before_state,
    after_state,
    reddit_sources
  } = data

  return (
    <div className="results-container">
      <div className="hero-glow crimson-glow opacity-30"></div>
      <div className="hero-glow violet-glow opacity-30"></div>

      {/* Dashboard Top Header Navigation */}
      <header className="dashboard-header glassmorphic animate-fade-in">
        <div className="header-brand" onClick={() => navigate("/")}>
          <img src="/logo.png" alt="PainMap Brand Logo" className="header-logo-img" />
          <h2 className="header-logo-text">
            Pain<span className="logo-highlight">Map</span>
          </h2>
        </div>
        
        <div className="header-query-display">
          <span className="query-lbl font-accent uppercase">Target Scan:</span>
          <span className="query-val">"{domain}"</span>
        </div>

        <button onClick={() => navigate("/")} className="back-btn font-accent">
          ← Scan Another Market
        </button>
      </header>

      {/* Metrics Strip */}
      <div className="metrics-strip glassmorphic animate-slide-up">
        <div className="metric-strip-item">
          <span className="lbl font-accent">RUN ID</span>
          <span className="val text-glow-purple">{run_id}</span>
        </div>
        
        <div className="metric-strip-item">
          <span className="lbl font-accent">API COMPUTE COST</span>
          <span className="val text-glow-green">${cost_usd?.toFixed(5)}</span>
        </div>

        <div className="metric-strip-item">
          <span className="lbl font-accent">PIPELINE LATENCY</span>
          <span className="val text-glow-blue">{(latency_ms / 1000).toFixed(2)} seconds</span>
        </div>

        <div className="metric-strip-item font-accent text-success">
          <span className="pulse-dot green"></span>
          <span className="val">AUDIT LOG `painmap_trace.json` SECURED</span>
        </div>
      </div>

      {/* Dashboard Primary Grid */}
      <div className="dashboard-grid">
        {/* LEFT COLUMN: Data Ingestion & Analysis Insights */}
        <div className="dashboard-column left-column">
          {/* Noise Purge Log Banner */}
          <FilterSummary summary={filter_summary} />

          {/* Transformation Matrix */}
          <BeforeAfterComparison before={before_state} after={after_state} />

          {/* Clustered Pain Themes */}
          <div className="pain-themes-group animate-slide-up">
            <h3 className="section-title">Clustered Target Pain Themes</h3>
            <p className="section-subtitle font-accent">
              Gemini 2.5 Flash identified {after_state?.pain_themes?.length || 0} distinct market themes. Click to inspect complaints.
            </p>
            
            <div className="themes-stack">
              {after_state?.pain_themes && after_state.pain_themes.map((theme) => (
                <PainThemeCard key={theme.theme_id} theme={theme} />
              ))}
            </div>
          </div>

          {/* Contradiction Resolver Card */}
          <ContradictionCard contradiction={after_state?.contradiction} />

          {/* Reddit Source Evidence */}
          <RedditSources sources={reddit_sources} />
        </div>

        {/* RIGHT COLUMN: Opportunity Score & Strategic Decisions */}
        <div className="dashboard-column right-column">
          {/* Opportunity Scoring stress meter */}
          <OpportunityScore 
            score={after_state?.opportunity_score} 
            breakdown={after_state?.score_breakdown}
            sdgLabel={after_state?.sdg_primary}
          />

          {/* 5-Step Agentic Action timeline */}
          <ActionChainTimeline steps={after_state?.action_chain} />

          {/* Core Product MVP Specification Brief */}
          {after_state?.product_brief && (
            <ProductBrief brief={after_state.product_brief} />
          )}

          {/* GTM outcome reach simulator */}
          <GTMSimulation gtm={after_state?.gtm_simulation} />

          {/* 30-day re-validation monitor profile */}
          <MonitoringPlan plan={after_state?.monitoring_plan} />
        </div>
      </div>

      <footer className="dashboard-footer">
        Google Antigravity Hackathon · Challenge 1 · AI Seekho 2026
      </footer>
    </div>
  )
}
