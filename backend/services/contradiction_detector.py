import os
import re
import json
import google.generativeai as genai
from .schemas import RawComplaint

SOURCE_CREDIBILITY = {
    "reddit": {"pk_context": 0.8, "global_context": 0.6},
    "hackernews": {"pk_context": 0.5, "global_context": 0.7},
    "trustpilot": {"pk_context": 0.4, "global_context": 0.8},
    "google_trends": {"pk_context": 0.9, "global_context": 0.5},
    "mock_feed": {"pk_context": 0.3, "global_context": 0.3}
}

def get_val(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    try:
        return getattr(obj, key, default)
    except AttributeError:
        return default

def get_mock_contradiction(domain: str) -> dict:
    d = domain.lower()
    
    # Invoicing / Fintech
    if any(k in d for k in ["invoice", "pay", "bank", "remit", "cash", "money", "fintech", "freelance"]):
        return {
            "detected": True,
            "statement_a": "Reddit: Pakistani freelancers cannot find any invoicing software that supports PKR rupees or local bank settlements, making billing extremely painful.",
            "statement_b": "Trustpilot: QuickBooks rates 4.5/5 stars globally with reviews praising direct Chase bank integrations, automatic US tax declarations, and smooth credit card invoicing.",
            "source_a": "reddit",
            "source_b": "trustpilot",
            "credibility_a": 0.8,
            "credibility_b": 0.4,
            "resolution": "Trustpilot reviews represent standard US/European-market feedback. QuickBooks does not support Pakistani bank accounts natively, cannot invoice in PKR, and lacks local FBR tax compliance. An unmet geographic product gap is confirmed.",
            "resolution_type": "geographic_gap"
        }
        
    # Edtech
    elif any(k in d for k in ["learn", "teach", "school", "course", "edtech", "university", "education"]):
        return {
            "detected": True,
            "statement_a": "Reddit: High-definition online classes are totally unusable in rural Pakistani villages due to heavy mobile video buffering and expensive data limits.",
            "statement_b": "Trustpilot: Coursera rates 4.8/5 globally, celebrated for excellent HD video courses and professional career certifications.",
            "source_a": "reddit",
            "source_b": "trustpilot",
            "credibility_a": 0.8,
            "credibility_b": 0.5,
            "resolution": "Coursera relies on stable high-speed broadband prevalent in developed countries. In rural Pakistan, users depend on metered, congested cellular data. Video compression and offline packages are required. Demographic/Geographic gap confirmed.",
            "resolution_type": "demographic_gap"
        }
        
    # Logistics
    elif any(k in d for k in ["delivery", "courier", "logistic", "ship", "tracking", "cod", "route"]):
        return {
            "detected": True,
            "statement_a": "Reddit: Last-mile delivery takes up to 7 days for local merchants, and standard courier services take two weeks to reimburse COD cash back to sellers.",
            "statement_b": "Trustpilot: DHL Express ranks 4.7/5 globally with reviews hailing lightning-fast 24-hour shipping across continents.",
            "source_a": "reddit",
            "source_b": "trustpilot",
            "credibility_a": 0.9,
            "credibility_b": 0.4,
            "resolution": "DHL is optimized for international cross-border cargo with premium pricing. It does not provide localized Cash-on-Delivery reconciliation services or affordable last-mile rates required by local e-commerce merchants. Pricing/Geographic gap confirmed.",
            "resolution_type": "geographic_gap"
        }
        
    # Default SaaS
    else:
        return {
            "detected": True,
            "statement_a": "Reddit: Local users complain about the lack of PKR payment support and severe credit card international transaction blocks on standard tools.",
            "statement_b": "Trustpilot: Global SaaS tools receive excellent reviews praising their standard USD pricing plans and easy subscription processes.",
            "source_a": "reddit",
            "source_b": "trustpilot",
            "credibility_a": 0.8,
            "credibility_b": 0.4,
            "resolution": "Standard SaaS assumes frictionless USD card processing and western price elasticities. Pakistani business cards face security blocks and currency devaluations. Geographic gap confirmed.",
            "resolution_type": "geographic_gap"
        }

def detect_contradictions(complaints: list, domain: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    
    # Bypass Gemini API if mock key is configured
    if not api_key or "mock" in api_key.lower():
        print("Gemini API key is mock or missing. Triggering smart mock contradiction engine.")
        return get_mock_contradiction(domain)
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        # Build text sample
        texts = []
        for c in complaints[:35]:
            source = get_val(c, "source")
            content = get_val(c, "content", "")
            texts.append(f"[{source}] {content[:150]}")
            
        prompt = f"""
Analyze these complaints about "{domain}" for contradictions between sources.
Look specifically for cases where global reviews (e.g., Trustpilot) praise a solution, while local market channels (e.g., Reddit) highlight direct failures due to geography, pricing, or tax policies.

COMPLAINTS:
{chr(10).join(texts)}

Return ONLY a valid JSON object matching the following structure exactly (no markdown formatting, no preambles):
{{
  "detected": true,
  "statement_a": "Claim statement from Source A (e.g. Reddit)",
  "statement_b": "Claim statement from Source B (e.g. Trustpilot)",
  "source_a": "reddit",
  "source_b": "trustpilot",
  "credibility_a": 0.8,
  "credibility_b": 0.4,
  "resolution": "Detailed explanation of why both statements can coexist (e.g., US market reviews are positive, but PK lacks bank rails, creating a geographic product gap)",
  "resolution_type": "geographic_gap"
}}
If no contradiction is found, set "detected" to false and "resolution_type" to "no_conflict".
Ensure the source_a and source_b fields are strictly one of 'reddit', 'hackernews', 'trustpilot', 'trends', or 'mock_feed'.
"""
        resp = model.generate_content(prompt)
        raw = resp.text.strip()
        # Clean markdown wrappers if returned
        raw = re.sub(r"```json|```", "", raw).strip()
        
        result = json.loads(raw)
        
        # Inject context credibility scores from our lookup table
        if result.get("detected"):
            src_a = result.get("source_a", "reddit")
            src_b = result.get("source_b", "trustpilot")
            result["credibility_a"] = SOURCE_CREDIBILITY.get(src_a, {}).get("pk_context", 0.5)
            result["credibility_b"] = SOURCE_CREDIBILITY.get(src_b, {}).get("pk_context", 0.5)
            
        return result
        
    except Exception as e:
        print(f"Gemini contradiction detection failed: {e}. Falling back to domain-specific fixtures.")
        return get_mock_contradiction(domain)
