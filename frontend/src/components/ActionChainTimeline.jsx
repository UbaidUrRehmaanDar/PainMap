import React, { useState } from "react"

export default function ActionChainTimeline({ steps }) {
  const [activeStep, setActiveStep] = useState(0)
  
  if (!steps || steps.length === 0) return null

  const getStepIcon = (action) => {
    switch (action) {
      case "VALIDATE": return "🔍"
      case "SCORE": return "📊"
      case "BRIEF": return "📝"
      case "SIMULATE": return "🧪"
      case "MONITOR": return "📡"
      default: return "⚙️"
    }
  }

  const currentStepData = steps[activeStep]

  return (
    <div className="timeline-section glassmorphic animate-slide-up">
      <h3 className="section-title">Strategist Action Chain Flow</h3>
      <p className="section-subtitle">A multi-step autonomous agentic workflow enforcing constraints and simulating product outcomes.</p>
      
      <div className="timeline-layout">
        {/* Timeline Sidebar (Steps Selector) */}
        <div className="timeline-steps-list">
          {steps.map((s, idx) => {
            const isActive = idx === activeStep
            const isCompleted = s.status === "completed"
            
            return (
              <button
                key={idx}
                onClick={() => setActiveStep(idx)}
                className={`timeline-step-row ${isActive ? "active-step" : ""} ${!isCompleted ? "skipped-step" : ""}`}
              >
                <div className="step-badge-indicator font-accent">Step {s.step}</div>
                <div className="step-action-name-container">
                  <span className="step-icon-span">{getStepIcon(s.action)}</span>
                  <span className="step-action-lbl font-accent">{s.action}</span>
                </div>
                <div className="step-status-tag-row">
                  <span className={`status-badge-mini ${isCompleted ? "status-ok" : "status-skipped"}`}>
                    {s.status}
                  </span>
                </div>
              </button>
            )
          })}
        </div>

        {/* Active Step Details Panel */}
        {currentStepData && (
          <div className="timeline-details-panel glassmorphic animate-scale-up">
            <div className="details-header">
              <div className="details-title-row">
                <span className="panel-icon">{getStepIcon(currentStepData.action)}</span>
                <div>
                  <h4 className="panel-title uppercase">Action: {currentStepData.action}</h4>
                  <span className="panel-meta-metrics font-accent">
                    Duration: {currentStepData.duration_ms}ms | API Cost: ${currentStepData.cost_usd.toFixed(5)}
                  </span>
                </div>
              </div>
            </div>

            <div className="details-body">
              {/* Input State Box */}
              <div className="state-box input-box">
                <div className="state-box-title font-accent uppercase">📥 INGESTED STATE PARAMETERS</div>
                <pre className="state-code">
                  {JSON.stringify(currentStepData.input_state, null, 2)}
                </pre>
              </div>

              {/* Output State Box */}
              <div className="state-box output-box">
                <div className="state-box-title font-accent uppercase">📤 TRANSITIONED STATE OUTPUT</div>
                <pre className="state-code">
                  {JSON.stringify(currentStepData.output_state, null, 2)}
                </pre>
              </div>
            </div>
            
            <div className="panel-footer font-accent">
              🤖 State transition executed successfully by Strategist Agent
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
