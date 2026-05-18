"""
Contradiction detection engine with source credibility scoring.
Detects conflicts between different data sources.
"""
import json
import re
from datetime import datetime
from .gemini_client import get_gemini_client

# Source credibility weights (context-dependent)
SOURCE_CREDIBILITY = {
    "reddit": {"pk_context": 0.8, "global_context": 0.6},
    "hackernews": {"pk_context": 0.5, "global_context": 0.7},
    "trustpilot": {"pk_context": 0.4, "global_context": 0.8},
    "google_trends": {"pk_context": 0.9, "global_context": 0.5},
    "mock_feed": {"pk_context": 0.3, "global_context": 0.3}
}

def score_credibility(complaint: dict, context: str = "pk_context") -> float:
    """
    Score credibility of a complaint based on source and context.
    
    Args:
        complaint: Complaint dict
        context: "pk_context" or "global_context"
    
    Returns:
        Credibility score (0.0 to 1.0)
    """
    source = complaint.get("source", "unknown")
    weights = SOURCE_CREDIBILITY.get(source, {"pk_context": 0.5, "global_context": 0.5})
    
    # Base credibility from source
    base_cred = weights.get(context, 0.5)
    
    # Recency factor (newer = more credible)
    try:
        timestamp = complaint.get("timestamp")
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        age_days = (datetime.now() - timestamp).days
        recency_factor = max(0.1, 1.0 - (age_days / 365) * 0.3)
    except:
        recency_factor = 0.7
    
    # Engagement factor (more upvotes = more credible)
    score = complaint.get("score", 0)
    engagement_factor = min(1.0, 0.5 + (score / 1000))
    
    return round(base_cred * recency_factor * engagement_factor, 3)


def detect_contradictions(complaints: list, pain_themes: list, domain: str) -> dict:
    """
    Detect contradictions between sources using Gemini.
    
    Args:
        complaints: List of filtered complaint dicts
        pain_themes: List of identified pain themes
        domain: The domain being analyzed
    
    Returns:
        {
            "detected": bool,
            "contradictions": [...],
            "stale_sources_flagged": [...],
            "overall_signal_consistency": "consistent|mixed|conflicted",
            "contradiction_summary": "..."
        }
    """
    if not complaints:
        return {
            "detected": False,
            "contradictions": [],
            "stale_sources_flagged": [],
            "overall_signal_consistency": "consistent",
            "contradiction_summary": "No complaints to analyze"
        }
    
    # Score credibility for all complaints
    for c in complaints:
        c["credibility_score"] = score_credibility(c, "pk_context")
    
    # Get high-credibility complaints
    high_cred = [c for c in complaints if c.get("credibility_score", 0) > 0.6]
    
    if len(high_cred) < 2:
        return {
            "detected": False,
            "contradictions": [],
            "stale_sources_flagged": [],
            "overall_signal_consistency": "consistent",
            "contradiction_summary": "Insufficient high-credibility data for contradiction analysis"
        }
    
    # Prepare for Gemini analysis
    high_cred_summary = [
        {
            "source": c.get("source"),
            "content": c.get("content", "")[:150],
            "credibility": c.get("credibility_score"),
            "timestamp": str(c.get("timestamp", ""))
        }
        for c in high_cred[:20]
    ]
    
    themes_summary = [
        {
            "title": t.get("title"),
            "description": t.get("description")
        }
        for t in pain_themes
    ]
    
    prompt = f"""You are a contradiction analyst. Given these complaints about "{domain}", identify conflicts between sources.

HIGH-CREDIBILITY COMPLAINTS (score > 0.6):
{json.dumps(high_cred_summary, indent=2)}

PAIN THEMES IDENTIFIED:
{json.dumps(themes_summary, indent=2)}

Return ONLY valid JSON:
{{
  "detected": true,
  "statement_a": "what source A claims",
  "statement_b": "what source B claims",
  "source_a": "reddit",
  "source_b": "trustpilot",
  "credibility_a": 0.8,
  "credibility_b": 0.4,
  "resolution": "Explanation of why both can be true (geographic/temporal/demographic gap)",
  "resolution_type": "geographic_gap|temporal_gap|demographic_gap|no_conflict"
}}

If no contradiction exists, set "detected": false and "resolution_type": "no_conflict".
Return raw JSON only, no markdown.
"""
    
    client = get_gemini_client()
    
    try:
        print(f"\n🔍 Detecting contradictions with Gemini...")
        
        raw = client.generate_content(prompt, temperature=0.7)
        
        if not raw:
            print("⚠️  Gemini returned None for contradiction detection")
            return _no_contradiction_result()
        
        # Strip markdown fences
        raw = raw.strip()
        raw = re.sub(r"```json\s*", "", raw)
        raw = re.sub(r"```\s*", "", raw)
        raw = raw.strip()
        
        result = json.loads(raw)
        
        # Inject credibility from our lookup table
        if result.get("detected"):
            src_a = result.get("source_a", "reddit")
            src_b = result.get("source_b", "trustpilot")
            result["credibility_a"] = SOURCE_CREDIBILITY.get(src_a, {}).get("pk_context", 0.5)
            result["credibility_b"] = SOURCE_CREDIBILITY.get(src_b, {}).get("pk_context", 0.5)
            
            print(f"✓ Contradiction detected: {src_a} vs {src_b}")
        else:
            print(f"✓ No contradictions detected")
        
        return result
        
    except json.JSONDecodeError as e:
        print(f"⚠️  JSON parse error in contradiction detection: {e}")
        return _no_contradiction_result()
    
    except Exception as e:
        print(f"⚠️  Contradiction detection error: {e}")
        return _no_contradiction_result()


def _no_contradiction_result() -> dict:
    """Return default no-contradiction result."""
    return {
        "detected": False,
        "resolution_type": "no_conflict",
        "resolution": "Analysis unavailable or no contradictions found"
    }
