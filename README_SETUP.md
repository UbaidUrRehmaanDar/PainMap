# 🚀 PainMap Backend - Setup Complete!

## ✅ What's Been Done

Your backend is now properly configured with:

### 1. **Multi-Key Gemini System** 
- Supports 3 Gemini API keys with automatic rotation
- Handles rate limits gracefully (15 req/min per key → 45 req/min total)
- Using `gemini-2.0-flash-exp` model
- Smart fallback and retry logic

### 2. **Complete Infrastructure**
- FastAPI application with CORS
- Health check endpoint working
- Data schemas defined (RawComplaint, PainTheme, Contradiction, ProductBrief)
- Package structure ready (services/, routers/, agents/)
- All dependencies installed

### 3. **Documentation & Tools**
- `BACKEND_SETUP.md` - Complete setup guide
- `API_KEYS_GUIDE.md` - How to get API keys
- `SETUP_SUMMARY.md` - Quick overview
- `verify_setup.py` - Automated verification

---

## 🎯 IMMEDIATE ACTION REQUIRED

### You need to add real API keys to `.env` file:

**Current status**: Using mock keys (system works but won't fetch real data)

**What to do**:

1. **Get Reddit API keys** (5 min):
   - Visit: https://www.reddit.com/prefs/apps
   - Create app (type: "script")
   - Copy Client ID and Secret

2. **Get 3 Gemini API keys** (10 min):
   - Visit: https://aistudio.google.com/app/apikey
   - Click "Create API Key" 3 times
   - Copy all 3 keys

3. **Update `backend/.env`**:
   ```env
   REDDIT_CLIENT_ID=your_actual_id
   REDDIT_CLIENT_SECRET=your_actual_secret
   GEMINI_API_KEY_1=AIzaSy...
   GEMINI_API_KEY_2=AIzaSy...
   GEMINI_API_KEY_3=AIzaSy...
   ```

4. **Verify**:
   ```bash
   cd backend
   python verify_setup.py
   ```

See **`API_KEYS_GUIDE.md`** for detailed instructions.

---

## 🏗️ What Needs to Be Built Next

Following the **PAINMAP_PLAN.md**, you need to implement:

### **Phase 1: Data Fetchers** (~4-5 hours)
Files to create in `services/`:
- `reddit_fetcher.py` - Fetch Reddit posts using PRAW
- `hn_fetcher.py` - Fetch Hacker News via Algolia API
- `trends_fetcher.py` - Fetch Google Trends data
- `trustpilot_fetcher.py` - Scrape Trustpilot reviews
- `mock_feed.py` - Generate mock real-time complaints

### **Phase 2: Intelligence Layer** (~5-6 hours)
Files to create in `services/`:
- `noise_filter.py` - Filter stale/low-quality data
- `gemini_clusterer.py` - Cluster complaints into themes
- `contradiction_detector.py` - Detect source contradictions

### **Phase 3: Action Chain** (~4-5 hours)
File to create in `agents/`:
- `strategist.py` - 5-step action chain (VALIDATE → SCORE → BRIEF → SIMULATE → MONITOR)

### **Phase 4: API Endpoints** (~2 hours)
Files to create in `routers/`:
- `ingest.py` - `/ingest/all` endpoint
- `orchestrate.py` - `/orchestrate/run` main pipeline

### **Phase 5: Test Fixtures** (~1 hour)
Files to create in `tests/fixtures/`:
- `reddit_sample.json` - Sample Reddit data
- `trustpilot_sample.json` - Sample reviews

**Total**: ~16-19 hours of implementation

---

## 📁 Current File Structure

```
backend/
├── main.py                          ✅ FastAPI app
├── requirements.txt                 ✅ Dependencies
├── .env                             ⚠️  Needs real API keys
├── .env.example                     ✅ Template
├── verify_setup.py                  ✅ Verification script
│
├── services/
│   ├── __init__.py                  ✅ Package init
│   ├── schemas.py                   ✅ Data models
│   ├── gemini_client.py             ✅ Multi-key Gemini client
│   ├── reddit_fetcher.py            ❌ TODO
│   ├── hn_fetcher.py                ❌ TODO
│   ├── trends_fetcher.py            ❌ TODO
│   ├── trustpilot_fetcher.py        ❌ TODO
│   ├── mock_feed.py                 ❌ TODO
│   ├── noise_filter.py              ❌ TODO
│   ├── gemini_clusterer.py          ❌ TODO
│   └── contradiction_detector.py    ❌ TODO
│
├── routers/
│   ├── __init__.py                  ✅ Package init
│   ├── ingest.py                    ❌ TODO
│   └── orchestrate.py               ❌ TODO
│
├── agents/
│   ├── __init__.py                  ✅ Package init
│   └── strategist.py                ❌ TODO
│
└── tests/
    └── fixtures/
        ├── reddit_sample.json       ❌ TODO
        └── trustpilot_sample.json   ❌ TODO
```

---

## 🧪 Testing Current Setup

### 1. Verify Setup
```bash
cd backend
python verify_setup.py
```

Expected (with mock keys):
```
✓ PASS: Dependencies
✓ PASS: File Structure
⚠️  FAIL: Environment Variables (mock keys)
✓ PASS: Gemini Client
```

### 2. Start Backend
```bash
uvicorn main:app --reload
```

Expected output:
```
✓ Gemini client initialized with 1 API key(s)
✓ Using model: gemini-2.0-flash-exp
INFO: Uvicorn running on http://127.0.0.1:8000
```

### 3. Test Health Endpoint
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status":"ok","version":"0.1.0"}
```

### 4. View API Docs
Open browser: http://localhost:8000/docs

---

## 🎓 Key Features Explained

### Gemini Multi-Key System

**Problem**: Gemini free tier = 15 requests/minute per key
**Solution**: Use 3 keys with automatic rotation

**How it works**:
```python
from services.gemini_client import get_gemini_client

client = get_gemini_client()  # Singleton instance
result = client.generate_content("Your prompt")
# If rate limited on key 1 → auto-switches to key 2
# If rate limited on key 2 → auto-switches to key 3
# If rate limited on key 3 → waits and retries key 1
```

**Benefits**:
- 3x throughput (45 req/min instead of 15)
- No manual key management
- Graceful degradation
- Automatic retry logic

### Data Schemas

All data models in `services/schemas.py`:

```python
from services.schemas import RawComplaint, PainTheme, Contradiction

# Create a complaint
complaint = RawComplaint(
    id="reddit_123",
    source="reddit",
    source_type="unstructured",
    content="Can't find affordable invoicing tool",
    url="https://reddit.com/...",
    score=42,
    timestamp=datetime.now(),
    author="user123",
    domain_tags=["fintech"],
    metadata={"subreddit": "freelance"}
)

# Convert to dict for JSON
data = complaint.to_dict()
```

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  PainMap Backend                         │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  FastAPI App (main.py)                         │    │
│  │  ✅ Health endpoint                            │    │
│  │  ✅ CORS middleware                            │    │
│  │  ❌ /ingest/all (TODO)                         │    │
│  │  ❌ /orchestrate/run (TODO)                    │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  Gemini Client (gemini_client.py)              │    │
│  │  ✅ Multi-key rotation                         │    │
│  │  ✅ Rate limit handling                        │    │
│  │  ✅ Model: gemini-2.0-flash-exp                │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  Data Schemas (schemas.py)                     │    │
│  │  ✅ RawComplaint                               │    │
│  │  ✅ PainTheme                                  │    │
│  │  ✅ Contradiction                              │    │
│  │  ✅ ProductBrief                               │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ❌ Data Fetchers (TODO)                                │
│  ❌ Intelligence Layer (TODO)                           │
│  ❌ Strategist Agent (TODO)                             │
└─────────────────────────────────────────────────────────┘
```

---

## 📖 Documentation Reference

| File | Purpose |
|------|---------|
| `PAINMAP_PLAN.md` | Complete 3-day implementation plan |
| `BACKEND_SETUP.md` | Detailed setup instructions |
| `API_KEYS_GUIDE.md` | How to get API keys |
| `SETUP_SUMMARY.md` | Quick overview |
| `README_SETUP.md` | This file |

---

## ✅ Pre-Implementation Checklist

Before starting Phase 1 (data fetchers):

- [ ] Read `API_KEYS_GUIDE.md`
- [ ] Get Reddit API keys
- [ ] Get 3 Gemini API keys
- [ ] Update `backend/.env` with real keys
- [ ] Run `python verify_setup.py` (all checks pass)
- [ ] Start backend: `uvicorn main:app --reload`
- [ ] Test health endpoint: `curl http://localhost:8000/health`
- [ ] Review `PAINMAP_PLAN.md` Phase 1 section

---

## 🚀 Quick Commands

```bash
# Verify setup
cd backend
python verify_setup.py

# Start backend
uvicorn main:app --reload

# Test health (in another terminal)
curl http://localhost:8000/health

# View API docs
# Open: http://localhost:8000/docs

# Check Gemini client
python -c "from services.gemini_client import get_gemini_client; print(get_gemini_client())"
```

---

## 💡 Pro Tips

1. **Start with fixtures**: Build `tests/fixtures/*.json` files FIRST before implementing fetchers. This prevents demo failures.

2. **Test incrementally**: After each fetcher, test it independently before moving to the next.

3. **Use the Gemini client**: Always use `get_gemini_client()` instead of creating new instances.

4. **Follow the plan**: The `PAINMAP_PLAN.md` has complete code for every component.

5. **Cache results**: The orchestrate endpoint should cache by domain to avoid re-fetching during demos.

---

## 🎯 Success Criteria

Your setup is complete when:

✅ `python verify_setup.py` shows all checks passing
✅ Backend starts without errors
✅ Health endpoint returns `{"status": "ok"}`
✅ Console shows "Gemini client initialized with 3 API key(s)"
✅ You understand the multi-key rotation system
✅ You've read the implementation plan

---

**Status**: 🟢 Backend foundation ready. Add API keys and start building!

**Next**: Get API keys → Update `.env` → Verify → Start Phase 1 (Data Fetchers)
