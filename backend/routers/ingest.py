"""
Data ingestion router.
Aggregates data from all 5 sources concurrently.
"""
from fastapi import APIRouter
from services.reddit_fetcher import fetch_reddit
from services.hn_fetcher import fetch_hn
import asyncio

router = APIRouter(prefix="/ingest", tags=["ingestion"])

@router.post("/all")
async def ingest_all(payload: dict):
    """
    Fetch data from all 5 sources concurrently.
    
    Request body:
    {
        "domain": "invoicing tools for Pakistani freelancers"
    }
    
    Returns:
    {
        "total": 170,
        "source_status": {...},
        "complaints": [...]
    }
    """
    domain = payload.get("domain", "")
    
    if not domain:
        return {
            "error": "domain is required",
            "total": 0,
            "source_status": {},
            "complaints": []
        }
    
    print(f"\n🔍 Ingesting data for domain: '{domain}'")
    print("=" * 60)
    
    # Fetch all sources concurrently using asyncio.gather
    results = await asyncio.gather(
        asyncio.to_thread(fetch_reddit, domain, 100),
        asyncio.to_thread(fetch_hn, domain, 50),
        return_exceptions=True  # Don't let one failure kill others
    )
    
    source_names = ["reddit", "hackernews"]
    all_complaints = []
    source_status = {}
    
    # Process results
    for name, result in zip(source_names, results):
        if isinstance(result, Exception):
            source_status[name] = {
                "status": "failed",
                "error": str(result),
                "count": 0
            }
            print(f"❌ {name}: FAILED - {result}")
        else:
            all_complaints.extend(result)
            source_status[name] = {
                "status": "ok",
                "count": len(result)
            }
            print(f"✓ {name}: {len(result)} items")
    
    print("=" * 60)
    print(f"✓ Total complaints fetched: {len(all_complaints)}")
    print()
    
    return {
        "total": len(all_complaints),
        "source_status": source_status,
        "complaints": [c.to_dict() for c in all_complaints],
        "domain": domain
    }


@router.get("/sources")
async def list_sources():
    """
    List all available data sources.
    """
    return {
        "sources": [
            {
                "name": "reddit",
                "type": "unstructured",
                "description": "Reddit posts from relevant subreddits",
                "subreddits": ["freelance", "entrepreneur", "startups", "pakistan", "SaaS"]
            },
            {
                "name": "hackernews",
                "type": "unstructured",
                "description": "Hacker News stories via Algolia API"
            },
            {
                "name": "trends",
                "type": "structured",
                "description": "Google Trends search interest data (Pakistan)",
                "timeframe": "12 months"
            },
            {
                "name": "trustpilot",
                "type": "semi_structured",
                "description": "Competitor reviews (fixture-based)"
            },
            {
                "name": "mock_feed",
                "type": "realtime",
                "description": "Simulated real-time complaint stream",
                "categories": ["fintech", "edtech", "logistics", "saas", "freelance", "healthcare", "ecommerce"]
            }
        ]
    }
