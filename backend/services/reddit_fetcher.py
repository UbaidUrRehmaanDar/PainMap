"""
Reddit data fetcher using PRAW.
Searches multiple subreddits and normalizes to RawComplaint schema.
"""
import requests
import os
from datetime import datetime
import time
from .schemas import RawComplaint

def fetch_reddit(domain: str, limit: int = 100) -> list[RawComplaint]:
    """
    Fetch Reddit posts matching domain keywords using public JSON endpoint.
    Falls back to fixture on rate limit or fetch failure.
    """
    try:
        subreddits = ["freelance", "entrepreneur", "startups", "pakistan", "SaaS"]
        complaints = []
        posts_per_sub = limit // len(subreddits)
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        
        for sub in subreddits:
            try:
                # Use Reddit's public search JSON endpoint
                url = f"https://www.reddit.com/r/{sub}/search.json"
                params = {
                    "q": domain,
                    "restrict_sr": 1,
                    "limit": posts_per_sub
                }
                response = requests.get(url, headers=headers, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    children = data.get('data', {}).get('children', [])
                    for child in children:
                        post = child['data']
                        complaints.append(RawComplaint(
                            id=f"reddit_{post.get('id', '')}",
                            source="reddit",
                            source_type="unstructured",
                            content=f"{post.get('title', '')}\n{post.get('selftext', '')}",
                            url=f"https://reddit.com{post.get('permalink', '')}",
                            score=post.get('score', 0),
                            timestamp=datetime.fromtimestamp(post.get('created_utc', time.time())),
                            author=str(post.get('author', 'unknown')),
                            domain_tags=[sub],
                            metadata={
                                "num_comments": post.get('num_comments', 0),
                                "subreddit": sub,
                                "upvote_ratio": post.get('upvote_ratio', 0.0),
                                "post_title": post.get('title', ''),
                                "post_id": post.get('id', '')
                            }
                        ))
                else:
                    print(f"Error fetching from r/{sub}: Status {response.status_code}")
            except Exception as e:
                print(f"Error fetching from r/{sub}: {e}")
                continue
        
        print(f"✓ Reddit: fetched {len(complaints)} posts")
        return complaints
        
    except Exception as e:
        print(f"⚠️  Reddit fetch failed: {e}")
        return []
