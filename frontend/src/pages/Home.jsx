import { useState, useEffect } from "react"
import { useNavigate } from "react-router-dom"

export default function Home() {
  const [domain, setDomain] = useState("")
  const [loading, setLoading] = useState(false)
  const [loadingStep, setLoadingStep] = useState(0)
  const [error, setError] = useState(null)
  const [config, setConfig] = useState({ domain_chips: [], loading_steps: [] })
  const navigate = useNavigate()

  useEffect(() => {
    const fetchConfig = async () => {
      try {
        const apiBase = import.meta.env.VITE_API_URL || "http://localhost:8000"
        const res = await fetch(`${apiBase}/config`)
        if (res.ok) {
          const data = await res.json()
          setConfig(data)
        }
      } catch (err) {
        console.error("Failed to fetch config", err)
      }
    }
    fetchConfig()
  }, [])

  useEffect(() => {
    let interval
    if (loading) {
      interval = setInterval(() => {
        setLoadingStep((prev) => {
          if (prev < config.loading_steps.length - 1) {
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

      // Handle backend validation errors (invalid_input, no data, etc.)
      if (data.error) {
        const msg = data.message ||
          (data.error === "No complaints fetched"
            ? `No market data found for "${targetDomain}". Try a more specific phrase like "invoicing tools for Pakistani freelancers".`
            : `Could not analyze "${targetDomain}". Please try a more descriptive market query.`)
        setError(msg)
        setLoading(false)
        return
      }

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
                {config.domain_chips.map((chip) => (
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
                {config.loading_steps.slice(0, loadingStep + 1).map((step, idx) => (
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
