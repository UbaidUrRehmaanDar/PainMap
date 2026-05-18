import os
import re
import json
import google.generativeai as genai
from .schemas import RawComplaint

def get_val(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    try:
        return getattr(obj, key, default)
    except AttributeError:
        return default

def get_domain_mock_themes(domain: str) -> list[dict]:
    d = domain.lower()
    
    # Invoicing / Fintech themes
    if any(k in d for k in ["invoice", "pay", "bank", "remit", "cash", "money", "fintech", "freelance"]):
        return [
            {
                "theme_id": "theme_fin_1",
                "title": "No PKR-native invoicing tool",
                "description": "Freelancers cannot find an invoicing tool that natively supports Pakistani rupees, local bank direct transfers, or FBR tax forms, causing significant compliance headaches.",
                "complaint_count": 9,
                "severity": "high",
                "sample_complaints": [
                    "Can't find affordable invoicing with PKR support",
                    "QuickBooks pricing is in USD and doesn't support local bank direct integration"
                ],
                "dominant_source": "reddit"
            },
            {
                "theme_id": "theme_fin_2",
                "title": "Exorbitant payment processing fees",
                "description": "Freelancers and agencies lose up to 5% of their total contract earnings to international payment platforms (Payoneer, Stripe via US LLC) in withdrawal fees and bad conversion spreads.",
                "complaint_count": 8,
                "severity": "high",
                "sample_complaints": [
                    "Every payment gateway charges 3%+ for international transfers",
                    "USD earnings get converted at terrible rates by local retail banks"
                ],
                "dominant_source": "mock_feed"
            },
            {
                "theme_id": "theme_fin_3",
                "title": "Missing local escrow mechanisms",
                "description": "No trusted domestic transaction system exists to protect local independent workers from non-paying clients for local B2B jobs.",
                "complaint_count": 5,
                "severity": "medium",
                "sample_complaints": [
                    "Too many local clients run away without paying after the work is done",
                    "Upwork and Fiverr fees are too expensive for small local jobs"
                ],
                "dominant_source": "reddit"
            }
        ]
        
    # Edtech themes
    elif any(k in d for k in ["learn", "teach", "school", "course", "edtech", "university", "education"]):
        return [
            {
                "theme_id": "theme_ed_1",
                "title": "Expensive USD pricing structures",
                "description": "Global learning platforms charge rates in USD that are completely mismatched with Pakistani student buying power, locking out underprivileged learners.",
                "complaint_count": 12,
                "severity": "high",
                "sample_complaints": [
                    "Course platforms don't support local payment methods and price in USD",
                    "Certificate programs cost $300+ which is 3 months salary here"
                ],
                "dominant_source": "reddit"
            },
            {
                "theme_id": "theme_ed_2",
                "title": "Severe video buffering on low bandwidth",
                "description": "Standard high-definition video feeds are too heavy for cellular internet in tier-2 towns and rural Pakistan, causing high student dropouts.",
                "complaint_count": 10,
                "severity": "high",
                "sample_complaints": [
                    "Video quality drops to 144p on rural Pakistani internet speeds",
                    "Struggling to stream lecture videos on mobile packages in villages"
                ],
                "dominant_source": "mock_feed"
            },
            {
                "theme_id": "theme_ed_3",
                "title": "Outdated curriculum missing Urdu language",
                "description": "Technical resources are mostly English-only and do not teach modern stack skills tailored to actual freelancing jobs or remote developer specs.",
                "complaint_count": 6,
                "severity": "medium",
                "sample_complaints": [
                    "No Urdu-medium technical courses exist for vocational students in rural regions",
                    "University curriculum is completely outdated compared to live market demand"
                ],
                "dominant_source": "mock_feed"
            }
        ]
        
    # Logistics themes
    elif any(k in d for k in ["delivery", "courier", "logistic", "ship", "tracking", "cod", "route"]):
        return [
            {
                "theme_id": "theme_log_1",
                "title": "Extremely slow last-mile delivery",
                "description": "Express deliveries in major urban hubs like Lahore and Karachi take up to a week, severely affecting e-commerce business operations.",
                "complaint_count": 15,
                "severity": "high",
                "sample_complaints": [
                    "Last-mile delivery in Lahore still takes 5–7 days for local e-commerce stores",
                    "Express shipping is a nightmare, delayed for days with no explanation"
                ],
                "dominant_source": "mock_feed"
            },
            {
                "theme_id": "theme_log_2",
                "title": "Manual COD cash reconciliation delays",
                "description": "Logistics providers take weeks to settle cash-on-delivery payments back to e-commerce merchants, completely freezing startup working capital.",
                "complaint_count": 11,
                "severity": "high",
                "sample_complaints": [
                    "COD (Cash on Delivery) reconciliation takes weeks, locking up merchant cash flow",
                    "COD returns process is completely manual and takes weeks to settle"
                ],
                "dominant_source": "reddit"
            },
            {
                "theme_id": "theme_log_3",
                "title": "Lack of real-time tracking systems",
                "description": "Local middle-tier couriers offer zero visibility, leading to high delivery failure rates because customers are not present at the drop-off time.",
                "complaint_count": 8,
                "severity": "medium",
                "sample_complaints": [
                    "No real-time tracking available for local small courier services",
                    "Customers reject deliveries because they have no idea what day it arrives"
                ],
                "dominant_source": "mock_feed"
            }
        ]
        
    # Default SaaS/General themes
    else:
        return [
            {
                "theme_id": "theme_gen_1",
                "title": "USD pricing unaffordable for local SMEs",
                "description": "Businesses are forced to pay subscription fees calculated in US Dollars, which inflate drastically with PKR currency devaluation.",
                "complaint_count": 10,
                "severity": "high",
                "sample_complaints": [
                    "USD pricing is unaffordable for local Pakistani startups and SMEs",
                    "Unable to pay for monthly SaaS because credit cards fail international blocks"
                ],
                "dominant_source": "mock_feed"
            },
            {
                "theme_id": "theme_gen_2",
                "title": "No localized support or bank rails",
                "description": "Critical SaaS platforms do not have local offices, support agents inside active Pakistani business hours, or integration with Pakistani bank gateways.",
                "complaint_count": 8,
                "severity": "high",
                "sample_complaints": [
                    "No local support team — 12-hour timezone difference kills operational productivity",
                    "No direct local payment integration, payments fail international validation rules"
                ],
                "dominant_source": "reddit"
            },
            {
                "theme_id": "theme_gen_3",
                "title": "Urdu interface options missing",
                "description": "Internal business tools lack multi-lingual localized views, preventing non-tech retail or field employees from inputting data successfully.",
                "complaint_count": 5,
                "severity": "medium",
                "sample_complaints": [
                    "Most SaaS tools don't have an Urdu interface option for non-tech warehouse staff",
                    "Workers make mistakes in billing because English interfaces are confusing"
                ],
                "dominant_source": "mock_feed"
            }
        ]

def cluster_complaints(complaints: list, domain: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    
    # Bypass Gemini API if mock key is configured
    if not api_key or "mock" in api_key.lower():
        print("Gemini API key is mock or missing. Triggering smart mock clustering engine.")
        return {"pain_themes": get_domain_mock_themes(domain)}
        
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.5-flash")
        
        # Build text sample
        texts = []
        for c in complaints[:45]:
            source = get_val(c, "source")
            content = get_val(c, "content", "")
            texts.append(f"[{source}] {content[:200]}")
            
        prompt = f"""
You are a senior market research analyst. Cluster these {len(texts)} complaints about "{domain}" into distinct, meaningful pain themes.

COMPLAINTS:
{chr(10).join(texts)}

Return ONLY a valid JSON object matching the following structure exactly (no markdown formatting, no preambles, no explanation):
{{
  "pain_themes": [
    {{
      "theme_id": "theme_1",
      "title": "Short theme title (max 6 words)",
      "description": "2-sentence detailed description of the pain",
      "complaint_count": 8,
      "severity": "high",
      "sample_complaints": ["first sample complaint text", "second sample complaint text"],
      "dominant_source": "reddit"
    }}
  ]
}}
Generate between 3 to 5 themes based on the complaints. Ensure the dominant_source is strictly one of 'reddit', 'hackernews', 'trustpilot', 'trends', or 'mock_feed'.
"""
        resp = model.generate_content(prompt)
        raw = resp.text.strip()
        # Clean markdown wrappers if returned
        raw = re.sub(r"```json|```", "", raw).strip()
        
        parsed = json.loads(raw)
        if not parsed.get("pain_themes"):
            raise ValueError("No themes returned in parsed JSON")
            
        return parsed
        
    except Exception as e:
        print(f"Gemini clustering failed: {e}. Falling back to domain-specific fixtures.")
        return {"pain_themes": get_domain_mock_themes(domain)}
