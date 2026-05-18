import { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"

const DOMAIN_CHIPS = [
  { text: "invoicing tools for Pakistani freelancers", icon: "💳" },
  { text: "edtech for rural Pakistan", icon: "🎓" },
  { text: "logistics last-mile delivery", icon: "🚚" },
  { text: "HR software for SMEs", icon: "👥" },
  { text: "telemedicine for Tier 2 cities", icon: "🏥" }
]

const LOADING_STEPS = [
  "Initializing Google Antigravity Agent Orchestrator...",
  "Watchdog Agent: Armed and monitoring telemetry...",
  "Scraper Agent: Launching 5 concurrent fetchers...",
  "Scraper Agent: Ingesting Reddit r/pakistan and r/freelance feeds...",
  "Scraper Agent: Harvesting HN Algolia search index...",
  "Scraper Agent: Scraping competitor Trustpilot reviews...",
  "Scraper Agent: Fetching regional Google Trends database...",
  "Scraper Agent: Tapping real-time SSE mock complaint stream...",
  "Analyst Agent: Deduplicating and cleaning raw complaint texts...",
  "Analyst Agent: Removing stale complaints (older than 180 days)...",
  "Analyst Agent: Clustering pain points via Gemini 2.5 Flash...",
  "Analyst Agent: Checking for cross-source market contradictions...",
  "Strategist Agent: Initiating 5-step Opportunity Action Chain...",
  "Strategist Agent: Step 1 - Validating domestic market gaps...",
  "Strategist Agent: Step 2 - Rating TAM, Feasibility, and SDG matches...",
  "Strategist Agent: Step 3 - Drafting high-fidelity MVP brief...",
  "Strategist Agent: Step 4 - Running GTM growth simulation models...",
  "Strategist Agent: Step 5 - Formulating 30-day automated monitoring...",
  "Watchdog Agent: Exporting trace audit log 'painmap_trace.json'...",
  "Pipeline run complete! Compiling final results payload..."
]

export default function Home() {
  const [domain, setDomain] = useState("")
  const [loading, setLoading] = useState(false)
  const [loadingStep, setLoadingStep] = useState(0)
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    let interval
    if (loading) {
      interval = setInterval(() => {
        setLoadingStep((prev) => {
          if (prev < LOADING_STEPS.length - 1) {
            return prev + 1
          }
          clearInterval(interval)
          return prev
        })
      }, 950) // advance log line every 950ms for realistic pacing
    } else {
      setLoadingStep(0)
    }
    return () => clearInterval(interval)
  }, [loading])

  const handleSearch = async (searchDomain) => {
    const targetDomain = searchDomain || domain
    if (!targetDomain.trim()) return

    setLoading(true)
    setError(null)
    setLoadingStep(0)

    try {
      const apiBase = import.meta.env.VITE_API_URL || "http://localhost:8000"
      const res = await fetch(`${apiBase}/orchestrate/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ domain: targetDomain })
      })
      
      if (!res.ok) {
        throw new Error("FastAPI pipeline returned a server error")
      }

      const data = await res.json()
      sessionStorage.setItem("painmap_result", JSON.stringify(data))
      navigate("/results")
    } catch (err) {
      console.error(err)
      setError("Failed to reach the PainMap agent orchestrator. Please check that the FastAPI server is running on port 8000.")
      setLoading(false)
    }
  }

  return (
    <div className="home-container">
      <div className="hero-glow crimson-glow"></div>
      <div className="hero-glow violet-glow"></div>
      
      <div className="home-content">
        {/* App Branding */}
        <div className="brand-header animate-fade-in">
          <img src="/logo.png" alt="PainMap Brand Logo" className="brand-logo-img" />
          <h1 className="logo-text">
            Pain<span className="logo-highlight">Map</span>
          </h1>
          <p className="tagline">Find where markets hurt. Know what to build next.</p>
        </div>

        {/* Custom Search Form */}
        {!loading ? (
          <div className="search-card glassmorphic animate-slide-up">
            <h2 className="card-title">Analyze a Market Opportunity</h2>
            <p className="card-subtitle">
              Enter any startup idea, industry, or geographic gap to trace consumer complaints and compile an investable brief.
            </p>

            <div className="input-group">
              <input
                type="text"
                value={domain}
                onChange={(e) => setDomain(e.target.value)}
                placeholder="e.g. invoicing tools for Pakistani freelancers"
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                className="search-input"
              />
              <button onClick={() => handleSearch()} className="search-button">
                Scan Market
              </button>
            </div>

            {error && <div className="error-banner">{error}</div>}

            {/* Quick Chips */}
            <div className="chips-section">
              <h3 className="chips-title">Popular Regional Scans</h3>
              <div className="chips-container">
                {DOMAIN_CHIPS.map((chip) => (
                  <button
                    key={chip.text}
                    onClick={() => {
                      setDomain(chip.text)
                      handleSearch(chip.text)
                    }}
                    className="chip-card"
                  >
                    <span className="chip-icon">{chip.icon}</span>
                    <span className="chip-text">{chip.text}</span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          /* Live Terminal Loader view */
          <div className="terminal-card glassmorphic animate-scale-up">
            <div className="terminal-header">
              <div className="terminal-dots">
                <span className="dot red"></span>
                <span className="dot yellow"></span>
                <span className="dot green"></span>
              </div>
              <div className="terminal-title">Active Antigravity Agent Orchestrator Pipeline</div>
            </div>
            
            <div className="terminal-body">
              <div className="terminal-logs">
                {LOADING_STEPS.slice(0, loadingStep + 1).map((step, idx) => (
                  <div key={idx} className={`log-line ${idx === loadingStep ? 'active-log' : ''}`}>
                    <span className="log-timestamp">[{new Date().toLocaleTimeString()}]</span>{" "}
                    <span className="log-chevron">&gt;</span>{" "}
                    <span className="log-message">{step}</span>
                  </div>
                ))}
              </div>
              
              <div className="terminal-spinner-container">
                <div className="pulse-loader"></div>
                <div className="loader-status">
                  Orchestrating agents... Please hold (approx. 20s)
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      <footer className="home-footer">
        Google Antigravity Hackathon · Challenge 1 · AI Seekho 2026
      </footer>
    </div>
  )
}
