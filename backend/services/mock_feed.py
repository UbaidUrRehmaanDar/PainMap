"""
Mock real-time complaint feed generator.
Provides domain-matched complaint templates for demo stability.
"""
import random
from datetime import datetime
from .schemas import RawComplaint

COMPLAINT_TEMPLATES = {
    "fintech": [
        "Can't find an affordable invoicing tool that supports PKR",
        "Every payment gateway charges 3%+ for international transfers",
        "No proper escrow service for Pakistani freelancers",
        "My client can't pay me directly — has to go through Payoneer first",
        "USD earnings get converted at terrible rates by local banks",
        "Payment processing takes 5-7 business days minimum",
        "No integration with local Pakistani banks like HBL or Meezan",
        "Transaction fees eat up 15% of my freelance income",
        "Can't accept payments in PKR from international clients",
        "Stripe doesn't support Pakistani accounts",
    ],
    "edtech": [
        "Course platforms don't support local payment methods",
        "Video quality drops to 144p on Pakistani internet speeds",
        "No Urdu-medium technical courses exist for rural students",
        "Certificate programs cost $300+ which is 3 months salary here",
        "Most online courses assume high-speed internet access",
        "No offline mode for downloading course materials",
        "Course content not relevant to Pakistani job market",
        "Time zones make live sessions impossible to attend",
        "No local language support for technical subjects",
        "Certificates not recognized by Pakistani employers",
    ],
    "logistics": [
        "Last-mile delivery in Lahore still takes 5–7 days",
        "No real-time tracking available for local courier services",
        "Returns process is completely manual and takes weeks",
        "Rural areas get zero coverage from major logistics providers",
        "COD (Cash on Delivery) not supported by most platforms",
        "Delivery charges are higher than product cost for small items",
        "No same-day delivery option in tier-2 cities",
        "Package tracking stops updating after leaving main city",
        "Customer service only available in Urdu, no English support",
        "Lost packages have no insurance or refund policy",
    ],
    "saas": [
        "USD pricing is unaffordable for Pakistani startups",
        "No local support team — 12-hour timezone difference kills productivity",
        "GDPR-compliant tools often block Pakistani IP addresses",
        "Most SaaS tools don't have an Urdu interface option",
        "Credit card required but most Pakistanis don't have international cards",
        "Free tiers too limited for small business needs",
        "No integration with local tools we actually use",
        "Documentation assumes Western business practices",
        "Customer support tickets take 48+ hours to respond",
        "Mobile apps don't work well on low-end Android devices",
    ],
    "freelance": [
        "Upwork's ID verification doesn't accept Pakistani NIC cards",
        "Fiverr gigs get fewer impressions for Pakistani sellers",
        "Payment withdrawal fees eat 15% of earnings",
        "No way to build a local portfolio — clients don't trust local reviews",
        "Profile gets flagged for using VPN to access platform",
        "Dispute resolution always favors international clients",
        "Can't receive payments under $100 due to withdrawal limits",
        "Platform takes 20% commission on top of payment processing fees",
        "No protection against clients who disappear after delivery",
        "Rating system biased against non-native English speakers",
    ],
    "healthcare": [
        "Telemedicine apps don't support Urdu consultations",
        "No integration with local pharmacies for prescription delivery",
        "Health records not compatible with Pakistani hospital systems",
        "Insurance claims process completely manual and paper-based",
        "No affordable health monitoring devices available locally",
        "Doctor availability limited to major cities only",
        "Prescription costs not covered by any digital health platform",
        "No emergency response integration with local ambulance services",
    ],
    "ecommerce": [
        "No COD option for online purchases",
        "Return policy requires shipping back at customer expense",
        "Product descriptions in English only, no Urdu",
        "Sizes don't match Pakistani body measurements",
        "Delivery takes 2-3 weeks from international sellers",
        "Customs charges not disclosed upfront",
        "No local customer service number to call",
        "Payment gateway rejects Pakistani debit cards",
    ],
}

def get_mock_complaints(domain: str, count: int = 20) -> list[RawComplaint]:
    """
    Generate mock complaints matching the domain.
    Returns realistic complaint templates for demo purposes.
    """
    domain_lower = domain.lower()
    
    # Match domain to category
    selected_category = "saas"  # default
    for category in COMPLAINT_TEMPLATES:
        if category in domain_lower or any(word in domain_lower for word in category.split()):
            selected_category = category
            break
    
    # Get templates for selected category + freelance (common pain)
    templates = COMPLAINT_TEMPLATES[selected_category].copy()
    if selected_category != "freelance":
        templates.extend(COMPLAINT_TEMPLATES["freelance"][:5])
    
    # Sample random complaints
    selected = random.sample(templates, min(count, len(templates)))
    
    complaints = []
    for i, template in enumerate(selected):
        complaints.append(RawComplaint(
            id=f"mock_{i}_{random.randint(1000, 9999)}",
            source="mock_feed",
            source_type="realtime",
            content=f"{template} — related to {domain}",
            url="https://painmap.app/feed/live",
            score=random.randint(5, 50),
            timestamp=datetime.now(),
            author="live_feed",
            domain_tags=["mock", selected_category],
            metadata={
                "category": selected_category,
                "template_index": i,
                "simulated": True
            }
        ))
    
    print(f"✓ Mock Feed: generated {len(complaints)} complaints for category '{selected_category}'")
    return complaints
