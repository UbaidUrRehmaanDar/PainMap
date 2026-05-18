# PainMap Backend Setup Guide

## ✅ Current Status

### What's Already Done:
- ✅ FastAPI application scaffold with CORS
- ✅ All Python dependencies installed
- ✅ File structure created (services, routers, agents)
- ✅ Data schemas defined (`RawComplaint`, `PainTheme`, `Contradiction`, `ProductBrief`)
- ✅ Gemini client with automatic key rotation (supports 3+ API keys)
- ✅ Environment configuration system

### What's Working:
- ✅ `/health` endpoint returns `{"status": "ok", "version": "0.1.0"}`
- ✅ Gemini client can rotate between multiple API keys on rate limits
- ✅ Environment variable loading from `.env` file

---

## 🔧 Setup Requirements

### 1. Get API Keys

#### Reddit API (PRAW)
1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Fill in:
   - **Name**: PainMap
   - **App type**: Select "script"
   - **Description**: Market research tool
   - **About URL**: (leave blank)
   - **Redirect URI**: http://localhost:8000
4. Click "Create app"
5. Copy:
   - **Client ID**: The string under "personal use script"
   - **Client Secret**: The "secret" field

#### Google Gemini API (3 keys recommended)
1. Go to https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Select a Google Cloud project (or create new)
4. Copy the API key
5. **Repeat 2 more times** to get 3 total keys (for rate limit handling)

### 2. Update `.env` File

Open `backend/.env` and replace the mock values:

```env
# Reddit API Credentials
REDDIT_CLIENT_ID=your_actual_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_actual_reddit_secret_here
REDDIT_USER_AGENT=painmap/1.0

# Google Gemini API Keys (Multiple keys for rate limit handling)
# Using gemini-2.0-flash-exp model
GEMINI_API_KEY_1=your_first_gemini_key_here
GEMINI_API_KEY_2=your_second_gemini_key_here
GEMINI_API_KEY_3=your_third_gemini_key_here
```

**Important Notes:**
- Keep the `REDDIT_USER_AGENT` as is
- You can add more Gemini keys (up to 9) by adding `GEMINI_API_KEY_4`, etc.
- The system will automatically rotate through keys when rate limits are hit

### 3. Verify Setup

Run the verification script:

```bash
cd backend
python verify_setup.py
```

Expected output:
```
✓ PASS: Dependencies
✓ PASS: File Structure
✓ PASS: Environment Variables
✓ PASS: Gemini Client
```

### 4. Start the Backend

```bash
cd backend
uvicorn main:app --reload
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

Test it:
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "ok", "version": "0.1.0"}
```

---

## 📋 What Still Needs to Be Built

### Phase 1: Data Fetchers (5 sources)
- ❌ `services/reddit_fetcher.py` - Fetch from Reddit using PRAW
- ❌ `services/hn_fetcher.py` - Fetch from Hacker News Algolia API
- ❌ `services/trends_fetcher.py` - Fetch from Google Trends
- ❌ `services/trustpilot_fetcher.py` - Scrape Trustpilot (with fixture fallback)
- ❌ `services/mock_feed.py` - Generate mock real-time complaints

### Phase 2: Intelligence Layer
- ❌ `services/noise_filter.py` - Filter stale/low-quality complaints
- ❌ `services/gemini_clusterer.py` - Cluster complaints into pain themes
- ❌ `services/contradiction_detector.py` - Detect contradictions between sources

### Phase 3: Action Chain
- ❌ `agents/strategist.py` - 5-step action chain:
  1. VALIDATE - Search existing solutions
  2. SCORE - Calculate opportunity score
  3. BRIEF - Generate product brief
  4. SIMULATE - Project GTM reach
  5. MONITOR - Set revalidation plan

### Phase 4: API Endpoints
- ❌ `routers/ingest.py` - `/ingest/all` endpoint (aggregate all sources)
- ❌ `routers/orchestrate.py` - `/orchestrate/run` endpoint (main pipeline)

### Phase 5: Test Fixtures
- ❌ `tests/fixtures/reddit_sample.json` - 20+ realistic Reddit posts
- ❌ `tests/fixtures/trustpilot_sample.json` - 15-20 review samples

---

## 🎯 Key Features Implemented

### Gemini Client with Key Rotation

The `services/gemini_client.py` provides:

- **Automatic key rotation**: When one key hits rate limit, automatically switches to next
- **Multiple retry attempts**: Tries each key twice before giving up
- **Error handling**: Handles rate limits, invalid keys, and other API errors
- **Singleton pattern**: One client instance shared across the app

Usage example:
```python
from services.gemini_client import get_gemini_client

client = get_gemini_client()
result = client.generate_content("Your prompt here")
```

### Data Schemas

All data models are defined in `services/schemas.py`:

- `RawComplaint` - Raw complaint from any source
- `PainTheme` - Clustered pain theme
- `Contradiction` - Detected contradiction
- `ProductBrief` - Generated product brief

---

## 🚀 Next Steps

1. **Get API keys** and update `.env` file
2. **Run verification**: `python verify_setup.py`
3. **Start backend**: `uvicorn main:app --reload`
4. **Build data fetchers** (Phase 1 from plan)
5. **Build intelligence layer** (Phase 2 from plan)
6. **Build action chain** (Phase 3 from plan)
7. **Wire up endpoints** (Phase 4 from plan)

---

## 📊 Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Backend                       │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │         /orchestrate/run (Main Pipeline)         │  │
│  └────────────────┬─────────────────────────────────┘  │
│                   │                                      │
│  ┌────────────────▼─────────────────────────────────┐  │
│  │  /ingest/all (Fetch from 5 sources)              │  │
│  │  - Reddit (PRAW)                                 │  │
│  │  - Hacker News (Algolia API)                     │  │
│  │  - Google Trends (pytrends)                      │  │
│  │  - Trustpilot (BeautifulSoup)                    │  │
│  │  - Mock Feed (Templates)                         │  │
│  └────────────────┬─────────────────────────────────┘  │
│                   │                                      │
│  ┌────────────────▼─────────────────────────────────┐  │
│  │  Intelligence Layer                              │  │
│  │  - Noise Filter (remove stale/low-quality)       │  │
│  │  - Gemini Clusterer (3-5 pain themes)           │  │
│  │  - Contradiction Detector (credibility scoring)  │  │
│  └────────────────┬─────────────────────────────────┘  │
│                   │                                      │
│  ┌────────────────▼─────────────────────────────────┐  │
│  │  Strategist Agent (5-step action chain)          │  │
│  │  1. VALIDATE → 2. SCORE → 3. BRIEF              │  │
│  │  4. SIMULATE → 5. MONITOR                        │  │
│  └──────────────────────────────────────────────────┘  │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Gemini Client (Key Rotation)                    │  │
│  │  - 3 API keys with automatic rotation            │  │
│  │  - Rate limit handling                           │  │
│  │  - Model: gemini-2.0-flash-exp                   │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## 🔍 Troubleshooting

### "No valid Gemini API keys found"
- Check that `.env` file exists in `backend/` folder
- Ensure API keys don't start with "mock_"
- Verify keys are valid at https://aistudio.google.com/app/apikey

### "Reddit API authentication failed"
- Verify `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` are correct
- Check that app type is "script" not "web app"
- Ensure redirect URI is set to `http://localhost:8000`

### "Module not found" errors
- Run: `pip install -r requirements.txt`
- Ensure you're in the `backend/` directory

### Port 8000 already in use
- Stop other processes using port 8000
- Or run on different port: `uvicorn main:app --reload --port 8001`

---

## 📝 Model Information

**Using**: `gemini-2.0-flash-exp`
- Fast inference (~2-3 seconds per call)
- Good JSON output reliability
- Free tier: 15 requests per minute per key
- With 3 keys: ~45 requests per minute total

---

## ✅ Verification Checklist

Before proceeding to build the rest:

- [ ] All dependencies installed (`pip list` shows fastapi, praw, google-generativeai, etc.)
- [ ] `.env` file has real API keys (not mock values)
- [ ] `python verify_setup.py` shows all checks passing
- [ ] `uvicorn main:app --reload` starts without errors
- [ ] `curl http://localhost:8000/health` returns `{"status": "ok"}`
- [ ] Gemini client initializes with 3 keys (check console output)

Once all checked, you're ready to build the data fetchers!
