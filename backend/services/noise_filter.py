"""
Noise filter for complaint data.
Removes stale, low-quality, duplicate, and off-topic complaints.
"""
from datetime import datetime, timedelta
from .schemas import RawComplaint

STALE_THRESHOLD_DAYS = 180  # 6 months
MIN_SCORE = 5

def filter_noise(complaints: list[RawComplaint], domain: str) -> dict:
    """
    Filter out low-quality complaints.
    
    Removes:
    - Stale posts (>6 months old, except trends/mock)
    - Low-score posts (<5 upvotes, except trends/mock)
    - Duplicate content
    - Off-topic posts
    
    Returns:
    {
        "kept": list[RawComplaint],
        "original_count": int,
        "kept_count": int,
        "removed_reasons": dict,
        "filter_summary": str
    }
    """
    original_count = len(complaints)
    kept = []
    removed_reasons = {
        "stale": 0,
        "low_signal": 0,
        "off_topic": 0,
        "duplicate": 0
    }
    
    seen_content = set()
    domain_words = set(domain.lower().split())
    
    for c in complaints:
        # Stale check (skip for trends and mock feed)
        if c.source not in ["google_trends", "mock_feed"]:
            age = datetime.now() - c.timestamp.replace(tzinfo=None)
            if age.days > STALE_THRESHOLD_DAYS:
                removed_reasons["stale"] += 1
                continue
        
        # Low signal check (skip for trends and mock feed)
        if c.source not in ["google_trends", "mock_feed"]:
            if c.score < MIN_SCORE:
                removed_reasons["low_signal"] += 1
                continue
        
        # Duplicate check (first 100 chars fingerprint)
        fingerprint = c.content[:100].lower().strip()
        if fingerprint in seen_content:
            removed_reasons["duplicate"] += 1
            continue
        seen_content.add(fingerprint)
        
        # Off-topic check (strict keyword match excluding generic terms)
        if c.source not in ["google_trends", "mock_feed"]:
            stop_words = {"app", "software", "tool", "platform", "for", "in", "and", "the", "a", "an", "of", "to", "with"}
            meaningful_domain_words = {w for w in domain_words if w not in stop_words and len(w) > 2}
            
            content_lower = c.content.lower()
            content_words = set(content_lower.split())
            
            # If the domain only had generic words, fall back to basic check
            check_set = meaningful_domain_words if meaningful_domain_words else domain_words
            
            # Count how many meaningful words exist in the post
            matches = len(check_set & content_words)
            
            # Check for substring matches too (e.g. "freelancer" matches "freelancers")
            if matches == 0:
                for dw in check_set:
                    if dw in content_lower:
                        matches += 1
                        
            if matches == 0:
                removed_reasons["off_topic"] += 1
                continue
        
        kept.append(c)
    
    filter_summary = f"Filtered {original_count - len(kept)} posts, kept {len(kept)} signals"
    
    print(f"\n📊 Noise Filter Results:")
    print(f"  Original: {original_count}")
    print(f"  Kept: {len(kept)}")
    print(f"  Removed: {original_count - len(kept)}")
    print(f"    - Stale: {removed_reasons['stale']}")
    print(f"    - Low signal: {removed_reasons['low_signal']}")
    print(f"    - Duplicate: {removed_reasons['duplicate']}")
    print(f"    - Off-topic: {removed_reasons['off_topic']}")
    
    return {
        "kept": kept,
        "original_count": original_count,
        "kept_count": len(kept),
        "removed_reasons": removed_reasons,
        "filter_summary": filter_summary
    }
