"""
Gemini-powered complaint clustering.
Groups complaints into 3-5 pain themes using Gemini 2.0 Flash Exp.
"""
import json
import re
from .gemini_client import get_gemini_client

# Fallback themes if Gemini fails
FALLBACK_THEMES = [
    {
        "theme_id": "theme_fallback",
        "title": "Analysis unavailable",
        "description": "Gemini analysis failed. Raw complaints are still available for manual review.",
        "complaint_count": 0,
        "severity": "unknown",
        "sample_complaints": [],
        "dominant_source": "unknown"
    }
]

def cluster_complaints(complaints: list, domain: str) -> dict:
    """
    Cluster complaints into 3-5 pain themes using Gemini.
    
    Args:
        complaints: List of complaint dicts (already filtered)
        domain: The domain being analyzed
    
    Returns:
        {
            "pain_themes": [
                {
                    "theme_id": "theme_1",
                    "title": "Short theme title",
                    "description": "2-sentence description",
                    "complaint_count": int,
                    "severity": "high|medium|low",
                    "sample_complaints": [
                        {
                            "text": "...",
                            "url": "...",
                            "source": "...",
                            "subreddit": "...",
                            "score": int,
                            "author": "..."
                        }
                    ],
                    "dominant_source": "reddit|hackernews|..."
                }
            ]
        }
    """
    if not complaints:
        print("⚠️  No complaints to cluster")
        return {"pain_themes": FALLBACK_THEMES}
    
    # Prepare complaint summaries (limit to top 50 by score)
    sorted_complaints = sorted(complaints, key=lambda x: x.get('score', 0), reverse=True)
    complaint_texts = [
        f"[ID: {idx}] [{c.get('source', 'unknown')}] {c.get('content', '')[:200]}"
        for idx, c in enumerate(sorted_complaints[:50])
    ]
    
    prompt = f"""You are a market research analyst. Analyze these {len(complaint_texts)} complaints about "{domain}".
Each complaint has a unique ID in the format "[ID: <number>]".

COMPLAINTS:
{chr(10).join(complaint_texts)}

Return ONLY valid JSON (no markdown fences, no preamble):
{{
  "pain_themes": [
    {{
      "theme_id": "theme_1",
      "title": "Short theme title (max 6 words)",
      "description": "2-sentence description of the pain",
      "complaint_count": <number>,
      "severity": "high|medium|low",
      "sample_complaints": [
        {{
          "id": <number>,
          "text": "Clean direct quote of the complaint (without the [ID: ...] prefix)"
        }}
      ],
      "dominant_source": "reddit|hackernews|trustpilot|trends|mock_feed"
    }}
  ]
}}

Generate 3–5 themes. Do not include any text outside the JSON object.
"""
    
    client = get_gemini_client()
    
    # Try twice with stricter instructions on second attempt
    for attempt in range(2):
        try:
            print(f"\n🤖 Clustering complaints with Gemini (attempt {attempt + 1}/2)...")
            
            raw = client.generate_content(prompt, temperature=0.7)
            
            if not raw:
                print(f"⚠️  Gemini returned None on attempt {attempt + 1}")
                if attempt == 0:
                    prompt += "\n\nCRITICAL: Return ONLY the JSON object. No text before or after."
                    continue
                return {"pain_themes": FALLBACK_THEMES}
            
            # Strip markdown fences if present
            raw = raw.strip()
            raw = re.sub(r"```json\s*", "", raw)
            raw = re.sub(r"```\s*", "", raw)
            raw = raw.strip()
            
            result = json.loads(raw)
            
            # Validate structure
            if "pain_themes" not in result:
                raise ValueError("Missing 'pain_themes' key")
            
            if len(result["pain_themes"]) < 3:
                print(f"⚠️  Only {len(result['pain_themes'])} themes generated, expected 3-5")
            
            # Resolve ID links back to actual RawComplaints with proper Reddit/HN URLs
            for theme in result.get("pain_themes", []):
                resolved_samples = []
                for sample in theme.get("sample_complaints", []):
                    # Check if sample is a dict with 'id'
                    if isinstance(sample, dict) and "id" in sample:
                        c_id = sample["id"]
                        if isinstance(c_id, (int, str)):
                            try:
                                idx = int(c_id)
                                if 0 <= idx < len(sorted_complaints):
                                    comp = sorted_complaints[idx]
                                    resolved_samples.append({
                                        "text": sample.get("text", comp.get("content", "")[:150]),
                                        "url": comp.get("url", ""),
                                        "source": comp.get("source", "unknown"),
                                        "subreddit": comp.get("metadata", {}).get("subreddit", ""),
                                        "score": comp.get("score", 0),
                                        "author": comp.get("author", "unknown")
                                    })
                                    continue
                            except ValueError:
                                pass
                    # Fallback if it is a simple string or fails to resolve
                    text_str = sample.get("text") if isinstance(sample, dict) else str(sample)
                    resolved_samples.append({
                        "text": text_str,
                        "url": "",
                        "source": "unknown",
                        "subreddit": "",
                        "score": 0,
                        "author": "unknown"
                    })
                theme["sample_complaints"] = resolved_samples
            
            print(f"✓ Clustered into {len(result['pain_themes'])} pain themes with resolved sources")
            return result
            
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON parse error on attempt {attempt + 1}: {e}")
            if attempt == 0:
                prompt += "\n\nCRITICAL: Return ONLY valid JSON. No markdown, no extra text."
                continue
            return {"pain_themes": FALLBACK_THEMES}
        
        except Exception as e:
            print(f"⚠️  Clustering error on attempt {attempt + 1}: {e}")
            if attempt == 0:
                continue
            return {"pain_themes": FALLBACK_THEMES}
    
    return {"pain_themes": FALLBACK_THEMES}

