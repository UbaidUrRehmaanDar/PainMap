# PainMap Backend - Setup Checklist

## ✅ Phase 0: Foundation (COMPLETED)

- [x] FastAPI application created
- [x] CORS middleware configured
- [x] Health endpoint working
- [x] All dependencies installed
- [x] Package structure created (services/, routers/, agents/)
- [x] Data schemas defined
- [x] Gemini multi-key client implemented
- [x] Environment configuration system
- [x] Verification script created
- [x] Documentation written

## ⚠️ Phase 0.5: API Keys (ACTION REQUIRED)

- [ ] Get Reddit Client ID from https://www.reddit.com/prefs/apps
- [ ] Get Reddit Client Secret
- [ ] Get Gemini API Key #1 from https://aistudio.google.com/app/apikey
- [ ] Get Gemini API Key #2
- [ ] Get Gemini API Key #3
- [ ] Update `backend/.env` with all keys
- [ ] Run `python verify_setup.py` (all checks pass)
- [ ] Start backend: `uvicorn main:app --reload`
- [ ] Test health endpoint: `curl http://localhost:8000/health`

## 📋 Phase 1: Data Fetchers (TODO - ~4-5 hours)

### Reddit Fetcher
- [ ] Create `services/reddit_fetcher.py`
- [ ] Implement `fetch_reddit(domain, limit)` function
- [ ] Add fixture fallback for rate limits
- [ ] Create `tests/fixtures/reddit_sample.json` (20+ posts)
- [ ] Test with sample domain

### Hacker News Fetcher
- [ ] Create `services/hn_fetcher.py`
- [ ] Implement `fetch_hn(domain, limit)` using Algolia API
- [ ] Test with sample domain

### Google Trends Fetcher
- [ ] Create `services/trends_fetcher.py`
- [ ] Implement `fetch_trends(domain)` using pytrends
- [ ] Handle Pakistan geo-targeting
- [ ] Test with sample domain

### Trustpilot Fetcher
- [ ] Create `services/trustpilot_fetcher.py`
- [ ] Implement BeautifulSoup scraper
- [ ] Add fixture fallback (primary mode)
- [ ] Create `tests/fixtures/trustpilot_sample.json` (15-20 reviews)
- [ ] Test with fixture

### Mock Feed Generator
- [ ] Create `services/mock_feed.py`
- [ ] Add 50+ complaint templates across 5 categories
- [ ] Implement `get_mock_complaints(domain, count)` function
- [ ] Test with different domains

## 📋 Phase 2: Intelligence Layer (TODO - ~5-6 hours)

### Noise Filter
- [ ] Create `services/noise_filter.py`
- [ ] Implement stale post filtering (>6 months)
- [ ] Implement low-score filtering (<5 upvotes)
- [ ] Implement duplicate detection
- [ ] Implement off-topic filtering
- [ ] Test with sample data

### Gemini Clusterer
- [ ] Create `services/gemini_clusterer.py`
- [ ] Implement `cluster_complaints(complaints, domain)` function
- [ ] Add JSON parsing with markdown fence stripping
- [ ] Add fallback themes for failures
- [ ] Test with sample complaints

### Contradiction Detector
- [ ] Create `services/contradiction_detector.py`
- [ ] Implement `detect_contradictions(complaints, domain)` function
- [ ] Add source credibility scoring
- [ ] Add resolution type detection
- [ ] Test with conflicting data

## 📋 Phase 3: Action Chain (TODO - ~4-5 hours)

### Strategist Agent
- [ ] Create `agents/strategist.py`
- [ ] Implement `StrategyChain` class
- [ ] Implement Action 1: VALIDATE (search existing solutions)
- [ ] Implement Action 2: SCORE (calculate opportunity score)
- [ ] Implement Action 3: BRIEF (generate product brief)
- [ ] Implement Action 4: SIMULATE (project GTM reach)
- [ ] Implement Action 5: MONITOR (set revalidation plan)
- [ ] Add step logging and state tracking
- [ ] Test full chain execution

## 📋 Phase 4: API Endpoints (TODO - ~2 hours)

### Ingest Router
- [ ] Create `routers/ingest.py`
- [ ] Implement `/ingest/all` POST endpoint
- [ ] Add concurrent fetching with `asyncio.gather`
- [ ] Add source status tracking
- [ ] Test with sample domain

### Orchestrate Router
- [ ] Create `routers/orchestrate.py`
- [ ] Implement `/orchestrate/run` POST endpoint
- [ ] Add in-memory caching by domain
- [ ] Wire up: ingest → filter → cluster → contradict → action chain
- [ ] Add before/after state tracking
- [ ] Add cost/latency metrics
- [ ] Export `painmap_trace.json`
- [ ] Test end-to-end pipeline

### Update Main App
- [ ] Import routers in `main.py`
- [ ] Register routers with app
- [ ] Test all endpoints via `/docs`

## 📋 Phase 5: Integration Testing (TODO - ~1 hour)

### Test Domains
- [ ] Test: "invoicing tools for Pakistani freelancers"
- [ ] Test: "edtech for rural Pakistan"
- [ ] Test: "logistics last-mile delivery"
- [ ] Verify all 5 sources return data
- [ ] Verify contradiction detection works
- [ ] Verify action chain completes
- [ ] Verify latency < 30 seconds
- [ ] Verify `painmap_trace.json` exports

## 📋 Phase 6: Documentation & Deployment (TODO - ~1 hour)

### Documentation
- [ ] Update README.md with usage examples
- [ ] Document API endpoints
- [ ] Add troubleshooting section

### Deployment
- [ ] Add `Procfile` for Railway
- [ ] Test deployment locally
- [ ] Deploy to Railway
- [ ] Test production endpoints

## 🎯 Success Criteria

### Foundation (Current)
- [x] Backend starts without errors
- [x] Health endpoint responds
- [x] Gemini client initializes with 3 keys
- [x] All dependencies installed

### Phase 1 Complete
- [ ] All 5 data sources fetch successfully
- [ ] Fixture fallbacks work
- [ ] ~170 raw complaints collected

### Phase 2 Complete
- [ ] Noise filter reduces to ~22 high-signal posts
- [ ] Gemini clusters into 3-5 pain themes
- [ ] Contradiction detection works with credibility scoring

### Phase 3 Complete
- [ ] All 5 action steps execute
- [ ] Opportunity score calculated
- [ ] Product brief generated (if score > 5.0)

### Phase 4 Complete
- [ ] `/ingest/all` returns aggregated data
- [ ] `/orchestrate/run` returns complete pipeline result
- [ ] Caching works for repeated domains
- [ ] Trace file exports correctly

### Phase 5 Complete
- [ ] 3 test domains work end-to-end
- [ ] Total latency < 30 seconds
- [ ] No errors in console
- [ ] Results match expected format

## 📊 Progress Tracking

| Phase | Status | Time Estimate | Actual Time |
|-------|--------|---------------|-------------|
| Phase 0: Foundation | ✅ DONE | 2-3h | - |
| Phase 0.5: API Keys | ⚠️ PENDING | 15min | - |
| Phase 1: Data Fetchers | ❌ TODO | 4-5h | - |
| Phase 2: Intelligence | ❌ TODO | 5-6h | - |
| Phase 3: Action Chain | ❌ TODO | 4-5h | - |
| Phase 4: Endpoints | ❌ TODO | 2h | - |
| Phase 5: Testing | ❌ TODO | 1h | - |
| Phase 6: Deploy | ❌ TODO | 1h | - |
| **TOTAL** | **5% DONE** | **19-23h** | **-** |

## 🚀 Quick Commands

```bash
# Verify current setup
cd backend
python verify_setup.py

# Start backend
uvicorn main:app --reload

# Test health
curl http://localhost:8000/health

# View API docs
# Open: http://localhost:8000/docs

# Run specific tests (once implemented)
pytest tests/test_reddit_fetcher.py
pytest tests/test_gemini_clusterer.py
```

## 📖 Reference Documents

- `README_SETUP.md` - Quick start guide
- `BACKEND_SETUP.md` - Complete setup instructions
- `API_KEYS_GUIDE.md` - How to get API keys
- `SETUP_SUMMARY.md` - Overview
- `PAINMAP_PLAN.md` - Full 3-day implementation plan
- `CHECKLIST.md` - This file

---

**Current Status**: ✅ Foundation complete, ⚠️ API keys needed, ❌ Implementation pending

**Next Step**: Get API keys → Update `.env` → Start Phase 1 (Data Fetchers)
