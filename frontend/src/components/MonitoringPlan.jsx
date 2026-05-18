import React from "react"

export default function MonitoringPlan({ plan }) {
  if (!plan) return null
  
  const { revalidation_date, signals, monthly_cost_usd } = plan

  return (
    <div className="monitoring-section glassmorphic animate-slide-up">
      <h3 className="section-title">Automated Re-Validation Plan</h3>
      <p className="section-subtitle">Armed signals trace schedules to flag market shifts, pricing changes, or new competitor entries.</p>
      
      <div className="monitoring-body-grid">
        {/* Signals Checklist */}
        <div className="monitoring-signals-card">
          <h4 className="monitoring-card-title uppercase font-accent">📡 Active Traced Telemetry Signals</h4>
          <ul className="monitoring-signals-list">
            {signals && signals.map((sig, idx) => (
              <li key={idx}>
                <span className="signal-checkbox">✓</span>
                <span className="signal-text text-grayed">{sig}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Schedule metadata */}
        <div className="monitoring-schedule-card">
          <h4 className="monitoring-card-title uppercase font-accent">⏱️ Run Schedule Specification</h4>
          
          <div className="schedule-row">
            <div className="schedule-item">
              <span className="schedule-lbl font-accent">Re-Validation Cycle</span>
              <span className="schedule-val">Every 30 Days</span>
            </div>
            <div className="schedule-item">
              <span className="schedule-lbl font-accent">Next Auto-Scan Date</span>
              <span className="schedule-val text-glow-green">{revalidation_date || "2026-06-18"}</span>
            </div>
          </div>

          <div className="schedule-row">
            <div className="schedule-item">
              <span className="schedule-lbl font-accent">Traced Telemetry Cost</span>
              <span className="schedule-val text-glow-blue">${monthly_cost_usd || "0.09"}/month</span>
            </div>
            <div className="schedule-item">
              <span className="schedule-lbl font-accent">Watchdog State</span>
              <span className="schedule-val font-accent text-success">● ARMED / PASSIVE</span>
            </div>
          </div>
          
          <p className="schedule-footer text-grayed">
            The Watchdog Agent polls these endpoints in background cron cycles to report any negative/positive shifts directly to the workspace trace files.
          </p>
        </div>
      </div>
    </div>
  )
}
