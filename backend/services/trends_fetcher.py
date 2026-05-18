"""
Google Trends data fetcher using pytrends.
Targets Pakistan (geo='PK') for market-specific insights.
"""
from pytrends.request import TrendReq
from datetime import datetime
from .schemas import RawComplaint

def fetch_trends(domain: str) -> list[RawComplaint]:
    """
    Fetch Google Trends data for domain keywords.
    Returns 12 months of search interest data for Pakistan.
    """
    try:
        pytrends = TrendReq(hl='en-US', tz=300)  # PKT timezone
        
        # Build keyword list from domain
        keywords = [domain, f"{domain} problem", f"{domain} alternative"][:5]
        
        # Build payload with Pakistan geo-targeting
        pytrends.build_payload(keywords, timeframe='today 12-m', geo='PK')
        
        # Get interest over time
        df = pytrends.interest_over_time()
        
        complaints = []
        for date, row in df.iterrows():
            for kw in keywords:
                if kw in row and row[kw] > 0:
                    complaints.append(RawComplaint(
                        id=f"trends_{kw}_{date.strftime('%Y%m%d')}",
                        source="google_trends",
                        source_type="structured",
                        content=f"Search interest for '{kw}' was {row[kw]}/100 in Pakistan on {date.strftime('%Y-%m-%d')}",
                        url=f"https://trends.google.com/trends/explore?q={kw}&geo=PK",
                        score=int(row[kw]),
                        timestamp=datetime.combine(date, datetime.min.time()),
                        author="google_trends",
                        domain_tags=["trends", "structured"],
                        metadata={
                            "keyword": kw,
                            "interest_score": int(row[kw]),
                            "region": "PK",
                            "date": date.strftime('%Y-%m-%d')
                        }
                    ))
        
        print(f"✓ Google Trends: fetched {len(complaints)} data points")
        return complaints
        
    except Exception as e:
        print(f"⚠️  Google Trends fetch failed: {e}")
        return []
