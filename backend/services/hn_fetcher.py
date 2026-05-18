"""
Hacker News data fetcher using Algolia API.
No authentication required.
"""
import httpx
from datetime import datetime
from .schemas import RawComplaint

def fetch_hn(domain: str, limit: int = 50) -> list[RawComplaint]:
    """
    Fetch Hacker News stories matching domain keywords.
    Uses HN Algolia API (no auth needed).
    """
    try:
        url = "https://hn.algolia.com/api/v1/search"
        params = {
            "query": domain,
            "tags": "story",
            "hitsPerPage": limit
        }
        
        resp = httpx.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        complaints = []
        for hit in data.get("hits", []):
            # Combine title and story text
            content = hit.get('title', '')
            story_text = hit.get('story_text') or hit.get('text', '')
            if story_text:
                content += f"\n{story_text}"
            
            complaints.append(RawComplaint(
                id=f"hn_{hit['objectID']}",
                source="hackernews",
                source_type="unstructured",
                content=content,
                url=hit.get("url", f"https://news.ycombinator.com/item?id={hit['objectID']}"),
                score=hit.get("points", 0),
                timestamp=datetime.fromisoformat(hit["created_at"].replace("Z", "+00:00")),
                author=hit.get("author", "unknown"),
                domain_tags=["hackernews"],
                metadata={
                    "num_comments": hit.get("num_comments", 0),
                    "story_id": hit['objectID']
                }
            ))
        
        print(f"✓ Hacker News: fetched {len(complaints)} stories")
        return complaints
        
    except Exception as e:
        print(f"⚠️  Hacker News fetch failed: {e}")
        return []
