import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Safe, self-contained local .env parser to avoid extra package dependencies
def load_env():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    parts = line.split("=", 1)
                    if len(parts) == 2:
                        key, val = parts[0].strip(), parts[1].strip()
                        os.environ[key] = val
                        
load_env()

# Import routers after env vars are loaded to prevent configuration race conditions
try:
    from routers import ingest, analyze, orchestrate
    routers_available = True
except ImportError as e:
    routers_available = False
    print(f"⚠️  Routers not yet implemented: {e}")

app = FastAPI(title="PainMap API", version="0.1.0")

# Enable CORS for local cross-origin React frontend calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers if available
if routers_available:
    app.include_router(ingest.router)
    app.include_router(analyze.router)
    app.include_router(orchestrate.router)
    print("✓ Ingest router registered")
    print("✓ Analyze router registered")
    print("✓ Orchestrate router registered")

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}

@app.get("/config")
def get_config():
    return {
        "domain_chips": [
            { "text": "invoicing tools for Pakistani freelancers", "icon": "💳" },
            { "text": "edtech for rural Pakistan", "icon": "🎓" },
            { "text": "logistics last-mile delivery", "icon": "🚚" },
            { "text": "HR software for SMEs", "icon": "👥" },
            { "text": "telemedicine for Tier 2 cities", "icon": "🏥" }
        ],
        "loading_steps": [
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
    }
