# 🚀 PainMap Quick Start

## Current Status: ✅ Phase 0 Complete

Your backend foundation is ready with:
- Multi-key Gemini client (3+ keys supported)
- Model: **gemini-2.0-flash-exp** ✓
- Data schemas defined
- All dependencies installed

---

## ⚡ 3-Step Quick Start

### Step 1: Get API Keys (15 min)

#### Reddit (5 min)
1. https://www.reddit.com/prefs/apps
2. Create app (type: **script**)
3. Copy Client ID + Secret

#### Gemini (10 min)
1. https://aistudio.google.com/app/apikey
2. Create 3 API keys
3. Copy all 3

### Step 2: Update `.env` (2 min)

Open `backend/.env` and paste your keys:

```env
REDDIT_CLIENT_ID=your_id_here
REDDIT_CLIENT_SECRET=your_secret_here
REDDIT_USER_AGENT=painmap/1.0

GEMINI_API_KEY_1=AIzaSy...
GEMINI_API_KEY_2=AIzaSy...
GEMINI_API_KEY_3=AIzaSy...
```

### Step 3: Verify & Start (2 min)

```bash
cd backend
python verify_setup.py
uvicorn main:app --reload
```

Expected output:
```
✓ Gemini client initialized with 3 API key(s)
✓ Using model: gemini-2.0-flash-exp
INFO: Uvicorn running on http://127.0.0.1:8000
```

Test:
```bash
curl http://localhost:8000/health
```

---

## 📋 What's Next?

### Phase 1: Data Fetchers (4-5 hours)

Create these 7 files:

1. `services/reddit_fetcher.py` - Reddit API
2. `services/hn_fetcher.py` - Hacker News API
3. `services/trends_fetcher.py` - Google Trends
4. `services/trustpilot_fetcher.py` - Reviews (fixture-based)
5. `services/mock_feed.py` - Mock complaints
6. `routers/ingest.py` - Aggregator endpoint
7. `tests/fixtures/reddit_sample.json` - Fallback data

**See `IMPLEMENTATION_GUIDE.md` for complete code.**

---

## 🎯 Key Features

### Multi-Key Gemini Rotation
- 3 keys = 45 requests/min (vs 15 with 1 key)
- Automatic rotation on rate limits
- No manual key management

### Model Used
- **gemini-2.0-flash-exp** (as specified in plan)
- Fast inference (~2-3 seconds)
- Good JSON output
- Free tier: 15 req/min per key

---

## 📖 Documentation

- `IMPLEMENTATION_GUIDE.md` - Phase-by-phase implementation
- `PAINMAP_PLAN.md` - Complete spec (original)
- `BACKEND_SETUP.md` - Detailed setup guide
- `API_KEYS_GUIDE.md` - How to get API keys
- `CHECKLIST.md` - Progress tracking

---

## 🆘 Troubleshooting

### "No valid Gemini API keys found"
- Check `.env` file exists in `backend/` folder
- Ensure keys don't start with "mock_"
- Verify keys are ~39 characters

### "Reddit API authentication failed"
- Verify app type is "script"
- Check Client ID and Secret are correct
- Ensure redirect URI is `http://localhost:8000`

### "Module not found"
```bash
cd backend
pip install -r requirements.txt
```

---

## ✅ Verification Checklist

Before starting Phase 1:

- [ ] Reddit API keys added to `.env`
- [ ] 3 Gemini API keys added to `.env`
- [ ] `python verify_setup.py` shows all checks passing
- [ ] Backend starts: `uvicorn main:app --reload`
- [ ] Health endpoint works: `curl http://localhost:8000/health`
- [ ] Console shows: "Gemini client initialized with 3 API key(s)"
- [ ] Console shows: "Using model: gemini-2.0-flash-exp"

---

**Ready to build? Start with Phase 1 in `IMPLEMENTATION_GUIDE.md`!**
