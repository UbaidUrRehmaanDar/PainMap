from fastapi import APIRouter
from services.reddit_fetcher import fetch_reddit
from services.hn_fetcher import fetch_hn
from services.trends_fetcher import fetch_trends
from services.trustpilot_fetcher import fetch_competitor_reviews
from services.mock_feed import get_mock_complaints
import asyncio
from datetime import datetime

router = APIRouter(prefix="/ingest")

def complaint_to_dict(c) -> dict:
    d = c.__dict__.copy()
    if isinstance(d["timestamp"], datetime):
        d["timestamp"] = d["timestamp"].isoformat()
    return d

@router.post("/all")
async def ingest_all(domain: str):
    # Fetch all 5 sources concurrently in worker threads to prevent blocking the event loop
    results = await asyncio.gather(
        asyncio.to_thread(fetch_reddit, domain),
        asyncio.to_thread(fetch_hn, domain),
        asyncio.to_thread(fetch_trends, domain),
        asyncio.to_thread(fetch_competitor_reviews, domain),
        asyncio.to_thread(get_mock_complaints, domain),
        return_exceptions=True
    )
    
    source_names = ["reddit", "hackernews", "trends", "trustpilot", "mock_feed"]
    all_complaints = []
    source_status = {}
    
    for name, result in zip(source_names, results):
        if isinstance(result, Exception):
            print(f"Ingestion source '{name}' failed: {result}")
            source_status[name] = {"status": "failed", "error": str(result)}
        else:
            all_complaints.extend(result)
            source_status[name] = {"status": "ok", "count": len(result)}
            
    return {
        "total": len(all_complaints),
        "source_status": source_status,
        "complaints": [complaint_to_dict(c) for c in all_complaints]
    }
