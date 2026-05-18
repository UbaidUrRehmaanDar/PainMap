from datetime import datetime, timedelta

STALE_DAYS = 180
MIN_SCORE = 5

def get_val(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    try:
        return getattr(obj, key, default)
    except AttributeError:
        return default

def filter_noise(complaints: list, domain: str) -> dict:
    original = len(complaints)
    kept = []
    removed = {"stale": 0, "low_signal": 0, "off_topic": 0, "duplicate": 0}
    seen_fingerprints = set()
    
    domain_words = set(domain.lower().split())
    
    for c in complaints:
        source = get_val(c, "source")
        score = get_val(c, "score", 0)
        content = get_val(c, "content", "")
        timestamp_raw = get_val(c, "timestamp")
        
        # Parse timestamp safely
        if isinstance(timestamp_raw, str):
            try:
                timestamp = datetime.fromisoformat(timestamp_raw)
            except ValueError:
                timestamp = datetime.now()
        elif isinstance(timestamp_raw, datetime):
            timestamp = timestamp_raw
        else:
            timestamp = datetime.now()
            
        # 1. Skip temporal checks for google_trends and mock_feed
        if source not in ["google_trends", "mock_feed"]:
            age_days = (datetime.now() - timestamp).days
            if age_days > STALE_DAYS:
                removed["stale"] += 1
                continue
                
            if score < MIN_SCORE:
                removed["low_signal"] += 1
                continue
                
        # 2. Deduplication fingerprint check
        fingerprint = content[:100].lower().strip()
        if fingerprint in seen_fingerprints:
            removed["duplicate"] += 1
            continue
        seen_fingerprints.add(fingerprint)
        
        # 3. Off-topic verification (for unstructured feeds)
        if source not in ["google_trends", "mock_feed", "trustpilot"]:
            content_words = set(content.lower().split())
            # Check if there is at least one keyword overlap with search domain
            if not (domain_words & content_words):
                removed["off_topic"] += 1
                continue
                
        kept.append(c)
        
    return {
        "kept": kept,
        "original_count": original,
        "kept_count": len(kept),
        "removed_reasons": removed,
        "filter_summary": f"Filtered {original - len(kept)} posts, kept {len(kept)} signals"
    }
