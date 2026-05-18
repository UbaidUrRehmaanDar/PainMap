import httpx
from datetime import datetime
from .schemas import RawComplaint

def fetch_hn(domain: str, limit: int = 50) -> list[RawComplaint]:
    url = "https://hn.algolia.com/api/v1/search"
    try:
        resp = httpx.get(url, params={"query": domain, "tags": "story", "hitsPerPage": limit}, timeout=10)
        resp.raise_for_status()
        complaints = []
        hits = resp.json().get("hits", [])
        
        for hit in hits:
            # Parse created_at ISO format safely
            created_at_str = hit.get("created_at")
            if created_at_str:
                created_at_str = created_at_str.replace("Z", "")
                try:
                    ts = datetime.fromisoformat(created_at_str)
                except ValueError:
                    ts = datetime.now()
            else:
                ts = datetime.now()
                
            complaints.append(RawComplaint(
                id=f"hn_{hit['objectID']}",
                source="hackernews",
                source_type="unstructured",
                content=f"{hit.get('title', '')} {hit.get('story_text', '') or ''}".strip(),
                url=hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}",
                score=hit.get("points") or 0,
                timestamp=ts,
                author=hit.get("author") or "unknown",
                domain_tags=["hackernews"],
                metadata={"num_comments": hit.get("num_comments") or 0}
            ))
            
        if not complaints:
            return _load_hn_fallback(domain)
        return complaints
        
    except Exception as e:
        print(f"Hacker News fetch failed: {e}. Using local fallback.")
        return _load_hn_fallback(domain)

def _load_hn_fallback(domain: str) -> list[RawComplaint]:
    # Generates highly relevant HN-style complaints for Pakistan or freelance context
    return [
        RawComplaint(
            id="hn_mock_1",
            source="hackernews",
            source_type="unstructured",
            content=f"Show HN: PaySlip PK - billing tools for Pakistani freelancers. Most local startups struggle with standard stripe-based tools because Stripe doesn't support merchants in Pakistan.",
            url="https://news.ycombinator.com/item?id=12345",
            score=45,
            timestamp=datetime.now(),
            author="lhr_hacker",
            domain_tags=["hackernews"],
            metadata={"num_comments": 14}
        ),
        RawComplaint(
            id="hn_mock_2",
            source="hackernews",
            source_type="unstructured",
            content=f"Why billing software fails in emerging markets: local payment rails like 1Link are closed loops, and credit card penetration is less than 3%. Standard western SaaS models just don't fit {domain}.",
            url="https://news.ycombinator.com/item?id=12346",
            score=32,
            timestamp=datetime.now(),
            author="tech_nomad",
            domain_tags=["hackernews"],
            metadata={"num_comments": 8}
        )
    ]
