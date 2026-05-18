# PainMap Build Checklist

## ✅ Phase 0: Foundation (COMPLETE)

- [x] FastAPI app (`main.py`)
- [x] CORS middleware
- [x] Health endpoint
- [x] Gemini client with multi-key rotation
- [x] Data schemas
- [x] All dependencies installed
- [x] Model: **gemini-2.0-flash-exp** ✓

---

## 🔑 Phase 0.5: API Keys (DO THIS NOW - 15 min)

- [ ] Get Reddit Client ID from https://www.reddit.com/prefs/apps
- [ ] Get Reddit Client Secret
- [ ] Get Gemini API Key #1 from https://aistudio.google.com/app/apikey
- [ ] Get Gemini API Key #2
- [ ] Get Gemini API Key #3
- [ ] Update `backend/.env` with all 5 keys
- [ ] Run `python verify_setup.py` (all checks pass)
- [ ] Start backend: `uvicorn main:app --reload`
- [ ] Test: `curl http://localhost:8000/health`

---

## 📋 Phase 1: Data Fetchers (4-5 hours)

### Files to Create:

#### Data Fetchers (5 files)
- [ ] `services/reddit_fetcher.py` (60 min)
  - Function: `fetch_reddit(domain, limit) -> list[RawComplaint]`
  - Searches 5 subreddits: freelance, entrepreneur, startups, pakistan, SaaS
  - Fallback to fixture on rate limit

- [ ] `services/hn_fetcher.py` (30 min)
  - Function: `fetch_hn(domain, limit) -> list[RawComplaint]`
  - Uses HN Algolia API (no auth needed)

- [ ] `services/trends_fetcher.py` (45 min)
  - Function: `fetch_trends(domain) -> list[RawComplaint]`
  - Uses pytrends with geo='PK'
  - 12 months of data

- [ ] `services/trustpilot_fetcher.py` (30 min)
  - Function: `fetch_competitor_reviews(domain) -> list[RawComplaint]`
  - Fixture-first approach (more reliable)

- [ ] `services/mock_feed.py` (30 min)
  - Function: `get_mock_complaints(domain, count) -> list[RawComplaint]`
  - 50+ templates across 5 categories

#### Router (1 file)
- [ ] `routers/ingest.py` (30 min)
  - Endpoint: `POST /ingest/all`
  - Uses `asyncio.gather` for concurrent fetching
  - Returns: `{total, source_status, complaints}`

#### Test Fixtures (2 files)
- [ ] `tests/fixtures/reddit_sample.json` (20+ posts)
- [ ] `tests/fixtures/trustpilot_sample.json` (15-20 reviews)

#### Update Main
- [ ] Add `app.include_router(ingest.router)` to `main.py`

### Test Phase 1:
```bash
curl -X POST http://localhost:8000/ingest/all \
  -H "Content-Type: application/json" \
  -d '{"domain":"invoicing tools"}'
```

Expected: ~170 complaints from 5 sources

---

## 📋 Phase 2: Intelligence Layer (5-6 hours)

### Files to Create:

- [ ] `services/noise_filter.py` (45 min)
  - Function: `filter_noise(complaints, domain) -> dict`
  - Removes: stale (>6 months), low-score (<5), duplicates, off-topic
  - Returns: kept complaints + filter summary

- [ ] `services/gemini_clusterer.py` (90 min)
  - Function: `cluster_complaints(complaints, domain) -> dict`
  - Uses Gemini to cluster into 3-5 pain themes
  - Returns: `{pain_themes: [...]}`

- [ ] `services/contradiction_detector.py` (90 min)
  - Function: `detect_contradictions(complaints, domain) -> dict`
  - Credibility scoring per source
  - Returns: `{contradictions: [...], resolution: "..."}`

- [ ] `routers/analyze.py` (30 min)
  - Endpoint: `POST /analyze/full`
  - Chains: filter → cluster → contradict
  - Returns: full analysis

### Update Main:
- [ ] Add `app.include_router(analyze.router)` to `main.py`

---

## 📋 Phase 3: Action Chain (4-5 hours)

### Files to Create:

- [ ] `agents/strategist.py` (4-5 hours)
  - Class: `StrategyChain`
  - 5 actions:
    1. `action_validate()` - Search existing solutions
    2. `action_score()` - Calculate opportunity score
    3. `action_brief()` - Generate product brief
    4. `action_simulate()` - Project GTM reach
    5. `action_monitor()` - Set revalidation plan
  - Function: `run_action_chain(domain, pain_themes, contradictions, constraints) -> dict`
  - Returns: before/after state + all action results

---

## 📋 Phase 4: Orchestration (2 hours)

### Files to Create:

- [ ] `routers/orchestrate.py` (2 hours)
  - Endpoint: `POST /orchestrate/run`
  - Main pipeline:
    1. Check cache
    2. Call `/ingest/all`
    3. Call `filter_noise()`
    4. Call `cluster_complaints()`
    5. Call `detect_contradictions()`
    6. Call `run_action_chain()`
    7. Build before/after state
    8. Export `painmap_trace.json`
    9. Cache result
    10. Return complete result

### Update Main:
- [ ] Add `app.include_router(orchestrate.router)` to `main.py`

---

## 📋 Phase 5: Frontend (4-5 hours)

### Files to Create:

- [ ] `frontend/index.html` (90 min)
  - Domain input
  - 6 domain chips
  - Search button
  - Loading state

- [ ] `frontend/results.html` (120 min)
  - 8 sections:
    1. Header bar (cost, time, filter summary)
    2. Before/After state comparison
    3. Pain theme cards (3-5)
    4. Contradiction card
    5. Opportunity score
    6. Action chain timeline
    7. Product brief
    8. GTM simulation + monitoring plan

- [ ] `frontend/manifest.json` (15 min)
  - PWA configuration

- [ ] `frontend/sw.js` (30 min)
  - Service worker for offline support

---

## 📋 Phase 6: Integration & Demo (3-4 hours)

- [ ] Test 3 domains end-to-end
- [ ] Record demo video (3-5 min)
- [ ] Write README.md
- [ ] Deploy to Railway + Vercel

---

## 📊 Progress Summary

| Phase | Status | Time | Files |
|-------|--------|------|-------|
| Phase 0 | ✅ DONE | - | 7 |
| Phase 0.5 | ⏳ TODO | 15min | 0 |
| Phase 1 | ⏳ TODO | 4-5h | 8 |
| Phase 2 | ⏳ TODO | 5-6h | 4 |
| Phase 3 | ⏳ TODO | 4-5h | 1 |
| Phase 4 | ⏳ TODO | 2h | 1 |
| Phase 5 | ⏳ TODO | 4-5h | 4 |
| Phase 6 | ⏳ TODO | 3-4h | 2 |
| **TOTAL** | **5% DONE** | **23-28h** | **27** |

---

## 🚀 Quick Commands

```bash
# Verify setup
cd backend
python verify_setup.py

# Start backend
uvicorn main:app --reload

# Test health
curl http://localhost:8000/health

# Test ingest (after Phase 1)
curl -X POST http://localhost:8000/ingest/all \
  -H "Content-Type: application/json" \
  -d '{"domain":"invoicing tools"}'

# Test full pipeline (after Phase 4)
curl -X POST http://localhost:8000/orchestrate/run \
  -H "Content-Type: application/json" \
  -d '{"domain":"invoicing tools for Pakistani freelancers"}'
```

---

## 📖 Documentation Reference

- **QUICK_START.md** - Start here!
- **IMPLEMENTATION_GUIDE.md** - Complete code for Phase 1
- **PAINMAP_PLAN.md** - Full spec with all phases
- **API_KEYS_GUIDE.md** - How to get API keys
- **BUILD_CHECKLIST.md** - This file

---

**Current Status**: ✅ Phase 0 complete, ⏳ Get API keys next!
