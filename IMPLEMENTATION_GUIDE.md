# PainMap Implementation Guide

## ✅ PHASE 0 COMPLETE

Your backend is now properly set up with:
- ✅ FastAPI application with CORS
- ✅ Multi-key Gemini client (supports 3+ keys)
- ✅ Model: **gemini-2.0-flash-exp** (as specified)
- ✅ Data schemas (RawComplaint, PainTheme, Contradiction, ProductBrief)
- ✅ All dependencies installed
- ✅ Package structure ready

---

## 🔑 IMMEDIATE: Get API Keys

### Reddit API (5 minutes)
1. Go to: https://www.reddit.com/prefs/apps
2. Fill form:
   - **name**: PainMap
   - **App type**: ● script (third option)
   - **description**: Market research tool
   - **redirect uri**: http://localhost:8000
3. Click "create app"
4. Copy:
   - **Client ID** (under "personal use script")
   - **Client Secret** (the "secret" field)

### Gemini API (10 minutes)
1. Go to: https://aistudio.google.com/app/apikey
2. Click "Create API Key" **3 times**
3. Copy all 3 keys (start with `AIzaSy...`)

### Update `.env`
```env
REDDIT_CLIENT_ID=your_actual_client_id
REDDIT_CLIENT_SECRET=your_actual_secret
REDDIT_USER_AGENT=painmap/1.0

GEMINI_API_KEY_1=AIzaSy...first_key
GEMINI_API_KEY_2=AIzaSy...second_key
GEMINI_API_KEY_3=AIzaSy...third_key
```

### Verify
```bash
cd backend
python verify_setup.py
```

---

## 📋 PHASE 1: Data Ingestion (4-5 hours)

### Files to Create:

#### 1. `services/reddit_fetcher.py`
```python
import praw
import os
from datetime import datetime
from .schemas import RawComplaint

def fetch_reddit(domain: str, limit: int = 100) -> list[RawComplaint]:
    try:
        reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT")
        )
        
        subreddits = ["freelance", "entrepreneur", "startups", "pakistan", "SaaS"]
        complaints = []
        
        for sub in subreddits:
            for post in reddit.subreddit(sub).search(domain, limit=limit//len(subreddits)):
                complaints.append(RawComplaint(
                    id=post.id,
                    source="reddit",
                    source_type="unstructured",
                    content=f"{post.title}\n{post.selftext}",
                    url=f"https://reddit.com{post.permalink}",
                    score=post.score,
                    timestamp=datetime.fromtimestamp(post.created_utc),
                    author=str(post.author),
                    domain_tags=[sub],
                    metadata={"num_comments": post.num_comments, "subreddit": sub}
                ))
        
        return complaints
    except Exception as e:
        print(f"Reddit fetch failed: {e}, using fixture")
        return _load_reddit_fixture()

def _load_reddit_fixture():
    import json
    with open("tests/fixtures/reddit_sample.json") as f:
        data = json.load(f)
    return [RawComplaint(**r) for r in data]
```

#### 2. `services/hn_fetcher.py`
```python
import httpx
from datetime import datetime
from .schemas import RawComplaint

def fetch_hn(domain: str, limit: int = 50) -> list[RawComplaint]:
    url = "https://hn.algolia.com/api/v1/search"
    params = {"query": domain, "tags": "story", "hitsPerPage": limit}
    resp = httpx.get(url, params=params, timeout=10)
    resp.raise_for_status()
    
    complaints = []
    for hit in resp.json()["hits"]:
        complaints.append(RawComplaint(
            id=hit["objectID"],
            source="hackernews",
            source_type="unstructured",
            content=f"{hit.get('title', '')} {hit.get('story_text', '') or ''}",
            url=hit.get("url", f"https://news.ycombinator.com/item?id={hit['objectID']}"),
            score=hit.get("points", 0),
            timestamp=datetime.fromisoformat(hit["created_at"].replace("Z", "")),
            author=hit.get("author", "unknown"),
            domain_tags=["hackernews"],
            metadata={"num_comments": hit.get("num_comments", 0)}
        ))
    
    return complaints
```

#### 3. `services/trends_fetcher.py`
```python
from pytrends.request import TrendReq
from datetime import datetime
from .schemas import RawComplaint

def fetch_trends(domain: str) -> list[RawComplaint]:
    try:
        pytrends = TrendReq(hl='en-US', tz=300)
        keywords = [domain, f"{domain} problem", f"{domain} alternative"][:5]
        pytrends.build_payload(keywords, timeframe='today 12-m', geo='PK')
        df = pytrends.interest_over_time()
        
        complaints = []
        for date, row in df.iterrows():
            for kw in keywords:
                if kw in row and row[kw] > 0:
                    complaints.append(RawComplaint(
                        id=f"trends_{kw}_{date}",
                        source="google_trends",
                        source_type="structured",
                        content=f"Search interest for '{kw}' was {row[kw]}/100 in Pakistan",
                        url=f"https://trends.google.com/trends/explore?q={kw}&geo=PK",
                        score=int(row[kw]),
                        timestamp=datetime.combine(date, datetime.min.time()),
                        author="google_trends",
                        domain_tags=["trends", "structured"],
                        metadata={"keyword": kw, "interest_score": int(row[kw]), "region": "PK"}
                    ))
        
        return complaints
    except Exception as e:
        print(f"Trends fetch failed: {e}")
        return []
```

#### 4. `services/trustpilot_fetcher.py` (replaces G2)
```python
import json
from .schemas import RawComplaint
from datetime import datetime

def fetch_competitor_reviews(domain: str) -> list[RawComplaint]:
    # Fixture-first approach for demo stability
    try:
        return _load_fixture()
    except Exception as e:
        print(f"Fixture load failed: {e}")
        return []

def _load_fixture() -> list[RawComplaint]:
    with open("tests/fixtures/trustpilot_sample.json") as f:
        data = json.load(f)
    return [RawComplaint(**r) for r in data]
```

#### 5. `services/mock_feed.py`
```python
import random
from .schemas import RawComplaint
from datetime import datetime

COMPLAINT_TEMPLATES = {
    "fintech": [
        "Can't find an affordable invoicing tool that supports PKR",
        "Every payment gateway charges 3%+ for international transfers",
        "No proper escrow service for Pakistani freelancers",
        "My client can't pay me directly — has to go through Payoneer first",
        "USD earnings get converted at terrible rates by local banks",
    ],
    "edtech": [
        "Course platforms don't support local payment methods",
        "Video quality drops to 144p on Pakistani internet speeds",
        "No Urdu-medium technical courses exist for rural students",
        "Certificate programs cost $300+ which is 3 months salary here",
    ],
    "logistics": [
        "Last-mile delivery in Lahore still takes 5–7 days",
        "No real-time tracking available for local courier services",
        "Returns process is completely manual and takes weeks",
        "Rural areas get zero coverage from major logistics providers",
    ],
    "saas": [
        "USD pricing is unaffordable for Pakistani startups",
        "No local support team — 12-hour timezone difference kills productivity",
        "GDPR-compliant tools often block Pakistani IP addresses",
        "Most SaaS tools don't have an Urdu interface option",
    ],
    "freelance": [
        "Upwork's ID verification doesn't accept Pakistani NIC cards",
        "Fiverr gigs get fewer impressions for Pakistani sellers",
        "Payment withdrawal fees eat 15% of earnings",
        "No way to build a local portfolio — clients don't trust local reviews",
    ],
}

def get_mock_complaints(domain: str, count: int = 20) -> list[RawComplaint]:
    domain_lower = domain.lower()
    selected_category = "saas"
    
    for category in COMPLAINT_TEMPLATES:
        if category in domain_lower:
            selected_category = category
            break
    
    templates = COMPLAINT_TEMPLATES[selected_category]
    all_templates = templates + COMPLAINT_TEMPLATES["freelance"]
    selected = random.sample(all_templates, min(count, len(all_templates)))
    
    return [
        RawComplaint(
            id=f"mock_{i}",
            source="mock_feed",
            source_type="realtime",
            content=f"{t} — related to {domain}",
            url="https://painmap.app/feed/live",
            score=random.randint(5, 50),
            timestamp=datetime.now(),
            author="live_feed",
            domain_tags=["mock", selected_category],
            metadata={"category": selected_category, "index": i}
        )
        for i, t in enumerate(selected)
    ]
```

#### 6. `routers/ingest.py`
```python
from fastapi import APIRouter
from services.reddit_fetcher import fetch_reddit
from services.hn_fetcher import fetch_hn
from services.trends_fetcher import fetch_trends
from services.trustpilot_fetcher import fetch_competitor_reviews
from services.mock_feed import get_mock_complaints
import asyncio

router = APIRouter(prefix="/ingest")

@router.post("/all")
async def ingest_all(payload: dict):
    domain = payload.get("domain", "")
    
    results = await asyncio.gather(
        asyncio.to_thread(fetch_reddit, domain),
        asyncio.to_thread(fetch_hn, domain),
        asyncio.to_thread(fetch_trends, domain),
        asyncio.to_thread(fetch_competitor_reviews, domain),
        asyncio.to_thread(get_mock_complaints, domain),
        return_exceptions=True
    )
    
    source_names = ["reddit", "hackernews", "trends", "trustpilot", "mock_feed"]
    all_complaints, source_status = [], {}
    
    for name, result in zip(source_names, results):
        if isinstance(result, Exception):
            source_status[name] = {"status": "failed", "error": str(result)}
        else:
            all_complaints.extend(result)
            source_status[name] = {"status": "ok", "count": len(result)}
    
    return {
        "total": len(all_complaints),
        "source_status": source_status,
        "complaints": [c.to_dict() for c in all_complaints]
    }
```

#### 7. Create Test Fixtures

**`tests/fixtures/reddit_sample.json`**:
```json
[
  {
    "id": "reddit_001",
    "source": "reddit",
    "source_type": "unstructured",
    "content": "Can't find affordable invoicing tool for PKR. All tools are in USD.",
    "url": "https://reddit.com/r/freelance/comments/001",
    "score": 42,
    "timestamp": "2026-05-10T10:30:00",
    "author": "freelancer_pk",
    "domain_tags": ["freelance"],
    "metadata": {"subreddit": "freelance", "num_comments": 15}
  }
]
```

**`tests/fixtures/trustpilot_sample.json`**: Similar structure with 15-20 reviews

#### 8. Update `main.py`
```python
from routers import ingest

app.include_router(ingest.router)
```

---

## 🧪 Test Phase 1

```bash
cd backend
uvicorn main:app --reload
```

Test endpoint:
```bash
curl -X POST http://localhost:8000/ingest/all -H "Content-Type: application/json" -d "{\"domain\":\"invoicing tools\"}"
```

Expected: ~170 complaints from 5 sources

---

## 📊 Progress Tracking

| Phase | Status | Files Created |
|-------|--------|---------------|
| Phase 0 | ✅ DONE | 7 files |
| Phase 1 | ⏳ TODO | 7 files |
| Phase 2 | ⏳ TODO | 4 files |
| Phase 3 | ⏳ TODO | 1 file |
| Phase 4 | ⏳ TODO | Config |
| Phase 5 | ⏳ TODO | 2 HTML files |

---

## 🚀 Quick Commands

```bash
# Verify setup
python verify_setup.py

# Start backend
uvicorn main:app --reload

# Test health
curl http://localhost:8000/health

# Test ingest
curl -X POST http://localhost:8000/ingest/all -H "Content-Type: application/json" -d "{\"domain\":\"invoicing tools\"}"
```

---

## 📖 Next Steps

1. **Get API keys** (15 min)
2. **Update `.env`** (2 min)
3. **Verify setup** (1 min)
4. **Implement Phase 1** (4-5 hours)
5. **Test Phase 1** (30 min)
6. **Move to Phase 2** (Intelligence Layer)

Follow the complete plan in **`PAINMAP_PLAN.md`** for Phases 2-6.
