"""
Orchestration router - Main pipeline endpoint.
Chains: ingest → filter → cluster → contradict → action chain
"""
from fastapi import APIRouter
from routers.ingest import ingest_all
from services.noise_filter import filter_noise
from services.gemini_clusterer import cluster_complaints
from services.contradiction_detector import detect_contradictions
from agents.strategist import StrategyChain
from services.schemas import RawComplaint
from datetime import datetime
import time
import json
from pathlib import Path

router = APIRouter(prefix="/orchestrate", tags=["orchestration"])

# Simple in-memory cache
_cache = {}

@router.post("/run")
async def orchestrate_run(payload: dict):
    """
    Main pipeline: Ingest → Analyze → Action Chain
    
    Request body:
    {
        "domain": "invoicing tools for Pakistani freelancers"
    }
    
    Returns complete analysis with before/after state.
    """
    domain = payload.get("domain", "").strip()
    
    if not domain:
        return {"error": "domain is required"}

    # ── Input validation ───────────────────────────────────────────────────
    import re
    # Must be at least 5 characters
    if len(domain) < 5:
        return {
            "error": "invalid_input",
            "message": f"'{domain}' is too short to be a valid market domain. Please describe a real market, product, or problem (e.g. 'invoicing tools for Pakistani freelancers').",
            "domain": domain
        }
    # Must contain at least one space or common separator — single-word gibberish rejected
    word_count = len(domain.split())
    if word_count < 2 and not re.search(r'[\-_/]', domain):
        return {
            "error": "invalid_input",
            "message": f"'{domain}' doesn't look like a market domain. Please provide a descriptive phrase (e.g. 'remote work tools for developers in Pakistan').",
            "domain": domain
        }
    # Reject strings that are entirely non-alphabetic or look like nonsense
    alpha_ratio = sum(c.isalpha() for c in domain) / len(domain)
    if alpha_ratio < 0.5:
        return {
            "error": "invalid_input",
            "message": f"'{domain}' doesn't appear to be a valid market description. Please use real words.",
            "domain": domain
        }
        
    # Semantic LLM validation - strict YES/NO
    try:
        from services.gemini_client import get_gemini_client
        client = get_gemini_client()
        
        prompt = f"""
        Is "{domain}" a valid, specific startup idea, target market, or problem space?
        Answer ONLY with "YES" or "NO".
        
        Examples of NO: "hello world", "test", "asdf", "idk should be some app", "food", "software"
        Examples of YES: "invoicing for freelancers", "remote work tools", "logistics for local delivery"
        """
        
        raw_res = client.generate_content(prompt)
        
        if not raw_res:
            return {
                "error": "api_error",
                "message": "Gemini API validation failed. All API keys are exhausted or invalid.",
                "domain": domain
            }
            
        val_res = raw_res.strip().upper()
        
        if "NO" in val_res:
            return {
                "error": "invalid_input",
                "message": f"'{domain}' is not a valid startup idea or market space. Please provide a clear concept.",
                "domain": domain
            }
    except Exception as e:
        print(f"⚠️ Validation LLM failed: {e}")
        return {
            "error": "api_error",
            "message": f"Gemini API validation failed. Error: {str(e)}",
            "domain": domain
        }
    # ── End validation ─────────────────────────────────────────────────────
    
    # Check cache
    if domain in _cache:
        print(f"\n💾 Returning cached result for: '{domain}'")
        cached = _cache[domain].copy()
        cached["from_cache"] = True
        return cached
    
    print("\n" + "=" * 70)
    print(f"🚀 PAINMAP PIPELINE START: '{domain}'")
    print("=" * 70)
    
    pipeline_start = time.time()
    
    # Stage 1: Ingest
    print("\n📥 STAGE 1: DATA INGESTION")
    print("-" * 70)
    ingest_result = await ingest_all({"domain": domain})
    raw_complaints = ingest_result.get("complaints", [])
    
    if not raw_complaints:
        return {
            "error": "No complaints fetched",
            "domain": domain,
            "source_status": ingest_result.get("source_status", {})
        }
    
    # Stage 2: Filter noise
    print("\n🔍 STAGE 2: NOISE FILTERING")
    print("-" * 70)
    complaint_objects = []
    for c in raw_complaints:
        try:
            if isinstance(c.get('timestamp'), str):
                c['timestamp'] = datetime.fromisoformat(c['timestamp'])
            complaint_objects.append(RawComplaint(**c))
        except:
            continue
    
    filter_result = filter_noise(complaint_objects, domain)
    kept = filter_result["kept"]
    
    if not kept:
        return {
            "error": "No complaints passed noise filter",
            "domain": domain,
            "filter_summary": filter_result["filter_summary"]
        }
    
    # Stage 3: Cluster
    print("\n🧠 STAGE 3: CLUSTERING & CONTRADICTION DETECTION")
    print("-" * 70)
    kept_dicts = [c.to_dict() for c in kept]
    clustering = cluster_complaints(kept_dicts, domain)
    
    # Stage 4: Detect contradictions
    contradictions = detect_contradictions(
        kept_dicts,
        clustering.get("pain_themes", []),
        domain
    )
    
    # Stage 5: Action chain
    print("\n⚡ STAGE 4: ACTION CHAIN EXECUTION")
    print("-" * 70)
    constraints = {
        "min_complaints_for_validation": 10,
        "min_score_for_brief": 5.0,
        "max_competition": "crowded"
    }
    
    chain = StrategyChain(
        domain=domain,
        pain_themes=clustering.get("pain_themes", []),
        contradictions=contradictions,
        constraints=constraints
    )
    
    chain_result = chain.run()
    
    # Calculate totals
    pipeline_duration = int((time.time() - pipeline_start) * 1000)
    pipeline_cost = chain_result.get("total_cost_usd", 0) + 0.001  # Add ingest cost
    
    # Build result
    result = {
        "domain": domain,
        "run_id": f"run_{hash(domain) % 100000}",
        "status": "completed",
        "latency_ms": pipeline_duration,
        "cost_usd": round(pipeline_cost, 4),
        "filter_summary": filter_result["filter_summary"],
        "before_state": {
            **chain_result["before_state"],
            "raw_complaint_count": len(raw_complaints),
            "sources_fetched": list(ingest_result.get("source_status", {}).keys()),
        },
        "after_state": {
            **chain_result["after_state"],
            "kept_complaint_count": filter_result["kept_count"],
            "pain_themes": clustering.get("pain_themes", []),
            "contradictions": contradictions,
            "opportunity_score": chain_result["after_state"].get("product_opportunity", 0),
            "action_chain": chain_result["actions"],
            "product_brief": None,
            "gtm_simulation": None,
            "monitoring_plan": None
        },
        "trace_file": "painmap_trace.json",
        "chain_status": chain_result["chain_status"]
    }
    
    # Extract artifacts from actions
    for action in chain_result["actions"]:
        if action["id"] == "action_2_score" and action["artifact"]:
            result["after_state"]["score_breakdown"] = action["artifact"].get("score_breakdown", {})
            result["after_state"]["opportunity_score"] = action["artifact"].get("overall_score", 0)
            result["after_state"]["sdg_primary"] = action["artifact"].get("sdg_primary", "")
        elif action["id"] == "action_3_brief" and action["artifact"]:
            result["after_state"]["product_brief"] = action["artifact"]
        elif action["id"] == "action_4_simulate" and action["artifact"]:
            result["after_state"]["gtm_simulation"] = action["artifact"]
        elif action["id"] == "action_5_monitor" and action["artifact"]:
            result["after_state"]["monitoring_plan"] = action["artifact"]
    
    # Attach top Reddit sources (top 8 by score with URLs)
    reddit_sources = [
        {
            "title": (
                c.get("metadata", {}).get("post_title") or
                c.get("content", "").split("\n")[0][:120]
            ),
            "url": c.get("url", ""),
            "score": c.get("score", 0),
            "subreddit": c.get("metadata", {}).get("subreddit", ""),
            "comments": c.get("metadata", {}).get("num_comments", 0),
            "post_id": c.get("metadata", {}).get("post_id", "")
        }
        for c in sorted(raw_complaints, key=lambda x: x.get("score", 0), reverse=True)
        if c.get("source") == "reddit" and c.get("url")
    ][:10]
    result["reddit_sources"] = reddit_sources
    
    # Export trace
    trace_path = Path(__file__).parent.parent / "painmap_trace.json"
    try:
        with open(trace_path, "w") as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\n💾 Trace exported to: {trace_path}")
    except Exception as e:
        print(f"\n⚠️  Failed to export trace: {e}")
    
    # Cache result
    _cache[domain] = result
    
    print("\n" + "=" * 70)
    print(f"✅ PIPELINE COMPLETE")
    print(f"   Domain: {domain}")
    print(f"   Time: {pipeline_duration}ms ({pipeline_duration/1000:.1f}s)")
    print(f"   Cost: ${pipeline_cost:.4f}")
    print(f"   Complaints: {len(raw_complaints)} → {filter_result['kept_count']}")
    print(f"   Themes: {len(clustering.get('pain_themes', []))}")
    print(f"   Score: {result['after_state'].get('opportunity_score', 'N/A')}")
    print("=" * 70)
    print()
    
    return result


@router.get("/cache/clear")
async def clear_cache():
    """Clear the result cache."""
    global _cache
    count = len(_cache)
    _cache = {}
    return {"message": f"Cleared {count} cached results"}


@router.get("/cache/list")
async def list_cache():
    """List cached domains."""
    return {
        "cached_domains": list(_cache.keys()),
        "count": len(_cache)
    }
