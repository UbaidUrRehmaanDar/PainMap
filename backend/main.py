import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
from routers import ingest, orchestrate

app = FastAPI(title="PainMap API", version="0.1.0")

# Enable CORS for local cross-origin React frontend calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest.router)
app.include_router(orchestrate.router)

@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}
