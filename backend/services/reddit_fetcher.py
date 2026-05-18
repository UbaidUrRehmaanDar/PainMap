import os
import json
import praw
from datetime import datetime
from .schemas import RawComplaint

def fetch_reddit(domain: str, limit: int = 100) -> list[RawComplaint]:
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    
    # Check if real credentials are provided or if using placeholders
    if not client_id or "mock" in client_id.lower() or not client_secret or "mock" in client_secret.lower():
        print("Reddit API key not configured or mock. Using local fixture.")
        return _load_reddit_fixture()
        
    try:
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=os.getenv("REDDIT_USER_AGENT", "painmap/1.0")
        )
        # Search multiple business and local Pakistani channels
        subreddits = ["freelance", "entrepreneur", "startups", "pakistan", "SaaS"]
        complaints = []
        for sub in subreddits:
            try:
                for post in reddit.subreddit(sub).search(domain, limit=limit // len(subreddits)):
                    complaints.append(RawComplaint(
                        id=f"reddit_{post.id}",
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
            except Exception as sub_err:
                print(f"Failed to fetch from r/{sub}: {sub_err}")
                continue
        return complaints
    except Exception as e:
        print(f"Reddit fetch failed: {e}, using fixture fallback.")
        return _load_reddit_fixture()

def _load_reddit_fixture() -> list[RawComplaint]:
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        fixture_path = os.path.join(current_dir, "..", "tests", "fixtures", "reddit_sample.json")
        with open(fixture_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        complaints = []
        for r in data:
            # Parse timestamp string to datetime
            ts = datetime.fromisoformat(r["timestamp"])
            complaints.append(RawComplaint(
                id=r["id"],
                source=r["source"],
                source_type=r["source_type"],
                content=r["content"],
                url=r["url"],
                score=r["score"],
                timestamp=ts,
                author=r["author"],
                domain_tags=r["domain_tags"],
                metadata=r["metadata"]
            ))
        return complaints
    except Exception as err:
        print(f"Fixture load failed: {err}")
        return []
