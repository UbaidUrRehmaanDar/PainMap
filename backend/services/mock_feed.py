import random
from .schemas import RawComplaint
from datetime import datetime, timedelta

COMPLAINT_TEMPLATES = {
    "fintech": [
        "Can't find an affordable invoicing tool that supports PKR",
        "Every payment gateway charges 3%+ for international transfers",
        "No proper escrow service for Pakistani freelancers",
        "My client can't pay me directly — has to go through Payoneer first",
        "USD earnings get converted at terrible rates by local banks",
        "Cannot open a Stripe account in Pakistan, have to use expensive UK/US LLC routes",
        "FBR withholding taxes on freelance remittance is super confusing to declare"
    ],
    "edtech": [
        "Course platforms don't support local payment methods like Easypaisa or JazzCash",
        "Video quality drops to 144p on rural Pakistani internet speeds",
        "No Urdu-medium technical courses exist for vocational students",
        "Certificate programs cost $300+ which is 3 months salary here",
        "No hands-on mentorship in local coding bootcamps",
        "University curricula are completely outdated compared to live market demand"
    ],
    "logistics": [
        "Last-mile delivery in Lahore still takes 5–7 days for local e-commerce stores",
        "No real-time tracking available for local small courier services",
        "Returns process is completely manual and takes weeks to settle cash",
        "Rural areas get zero coverage from major premium logistics providers",
        "COD (Cash on Delivery) reconciliation takes weeks, locking up merchant cash flow",
        "High fuel prices make dispatching individual packages extremely unprofitable"
    ],
    "saas": [
        "USD pricing is unaffordable for Pakistani startups and SMEs",
        "No local support team — 12-hour timezone difference kills operational productivity",
        "GDPR-compliant tools often block Pakistani IP addresses randomly",
        "Most SaaS tools don't have an Urdu interface option for non-tech employees",
        "Unable to pay for monthly SaaS because credit cards fail international transaction blocks"
    ],
    "freelance": [
        "Upwork's ID verification doesn't accept Pakistani Smart NIC cards in some cases",
        "Fiverr gigs get fewer impressions for Pakistani sellers recently",
        "Payment withdrawal fees eat 15% of our overall earnings",
        "No way to build a local portfolio — domestic clients don't trust local platforms",
        "Frequent internet shutdowns destroy client trust and deadline reliability"
    ],
}

def get_mock_complaints(domain: str, count: int = 20) -> list[RawComplaint]:
    domain_lower = domain.lower()
    selected_category = "saas"  # Default fallback
    
    # Simple semantic mapping
    category_keywords = {
        "fintech": ["invoice", "pay", "bank", "remit", "cash", "money", "fintech", "hbl", "pkr"],
        "edtech": ["learn", "teach", "school", "course", "edtech", "university", "education", "student"],
        "logistics": ["delivery", "courier", "logistic", "ship", "tracking", "cod", "route"],
        "freelance": ["freelance", "upwork", "fiverr", "client", "gig", "contractor"]
    }
    
    found_match = False
    for category, keywords in category_keywords.items():
        if any(kw in domain_lower for kw in keywords):
            selected_category = category
            found_match = True
            break
            
    if not found_match:
        for category in COMPLAINT_TEMPLATES:
            if category in domain_lower:
                selected_category = category
                break
                
    templates = COMPLAINT_TEMPLATES[selected_category]
    all_templates = templates + COMPLAINT_TEMPLATES["freelance"]  # Mix freelance challenges into everything
    
    # Cap selection count
    sample_count = min(count, len(all_templates))
    selected = random.sample(all_templates, sample_count)
    
    complaints = []
    base_time = datetime.now()
    
    for i, t in enumerate(selected):
        # Stagger the timestamps over the last few days
        ts = base_time - timedelta(hours=random.randint(1, 72))
        complaints.append(RawComplaint(
            id=f"mock_feed_{selected_category}_{i}",
            source="mock_feed",
            source_type="realtime",
            content=f"{t} (Context: {domain})",
            url="https://painmap.app/feed/live",
            score=random.randint(5, 75),
            timestamp=ts,
            author=f"user_{random.randint(100, 999)}",
            domain_tags=["mock", selected_category],
            metadata={"category": selected_category, "index": i}
        ))
    return complaints
