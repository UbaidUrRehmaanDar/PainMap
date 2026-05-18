"""
Analysis router.
Chains noise filter → clustering → contradiction detection.
"""
from fastapi import APIRouter
from services.noise_filter import filter_noise
from services.gemini_clusterer import cluster_complaints
from services.contradiction_detector import detect_contradictions
from services.schemas import RawComplaint
from datetime import datetime

router = APIRouter(prefix="/analyze", tags=["analysis"])

@router.post("/full")
async def full_analysis(payload: dict):
    """
    Run full analysis pipeline on complaints.
    
    Request body:
    {
        "domain": "invoicing tools for Pakistani freelancers",
        "complaints": [...]  // Array of complaint objects
    }
    
    Returns:
    {
        "filter_summary": "Filtered X, kept Y",
        "removed_breakdown": {...},
        "pain_themes": [...],
        "contradictions": {...},
        "signal_consistency": "consistent|mixed|conflicted"
    }
    """
    domain = payload.get("domain", "")
    raw_complaints = payload.get("complaints", [])
    
    if not domain:
        return {"error": "domain is required"}
    
    if not raw_complaints:
        return {"error": "complaints array is required"}
    
    print(f"\n🧠 Analyzing {len(raw_complaints)} complaints for: '{domain}'")
    print("=" * 60)
    
    # Convert dicts to RawComplaint objects
    complaint_objects = []
    for c in raw_complaints:
        try:
            # Handle timestamp conversion
            if isinstance(c.get('timestamp'), str):
                c['timestamp'] = datetime.fromisoformat(c['timestamp'])
            complaint_objects.append(RawComplaint(**c))
        except Exception as e:
            print(f"⚠️  Skipping invalid complaint: {e}")
            continue
    
    # Step 1: Filter noise
    print("\n📊 Step 1: Filtering noise...")
    filter_result = filter_noise(complaint_objects, domain)
    kept = filter_result["kept"]
    
    if not kept:
        return {
            "error": "No complaints passed noise filter",
            "filter_summary": filter_result["filter_summary"],
            "removed_breakdown": filter_result["removed_reasons"],
            "pain_themes": [],
            "contradictions": {"detected": False},
            "signal_consistency": "insufficient_data"
        }
    
    # Step 2: Cluster into themes
    print("\n🤖 Step 2: Clustering into pain themes...")
    kept_dicts = [c.to_dict() for c in kept]
    clustering = cluster_complaints(kept_dicts, domain)
    
    # Step 3: Detect contradictions
    print("\n🔍 Step 3: Detecting contradictions...")
    contradictions = detect_contradictions(
        kept_dicts,
        clustering.get("pain_themes", []),
        domain
    )
    
    print("\n" + "=" * 60)
    print("✓ Analysis complete!")
    print()
    
    return {
        "filter_summary": filter_result["filter_summary"],
        "removed_breakdown": filter_result["removed_reasons"],
        "pain_themes": clustering.get("pain_themes", []),
        "contradictions": contradictions,
        "signal_consistency": contradictions.get("overall_signal_consistency", "unknown"),
        "kept_count": filter_result["kept_count"],
        "original_count": filter_result["original_count"]
    }


@router.post("/filter-only")
async def filter_only(payload: dict):
    """
    Run only noise filtering (for testing).
    """
    domain = payload.get("domain", "")
    raw_complaints = payload.get("complaints", [])
    
    complaint_objects = []
    for c in raw_complaints:
        try:
            if isinstance(c.get('timestamp'), str):
                c['timestamp'] = datetime.fromisoformat(c['timestamp'])
            complaint_objects.append(RawComplaint(**c))
        except:
            continue
    
    filter_result = filter_noise(complaint_objects, domain)
    
    return {
        "filter_summary": filter_result["filter_summary"],
        "removed_breakdown": filter_result["removed_reasons"],
        "kept_count": filter_result["kept_count"],
        "original_count": filter_result["original_count"],
        "kept_complaints": [c.to_dict() for c in filter_result["kept"]]
    }


@router.post("/cluster-only")
async def cluster_only(payload: dict):
    """
    Run only clustering (for testing).
    """
    domain = payload.get("domain", "")
    complaints = payload.get("complaints", [])
    
    clustering = cluster_complaints(complaints, domain)
    
    return clustering
