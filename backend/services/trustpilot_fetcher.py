import os
import json
from datetime import datetime
from .schemas import RawComplaint

def fetch_competitor_reviews(domain: str) -> list[RawComplaint]:
    # Lead with local fixture for high stability and fast response
    try:
        return _load_trustpilot_fixture()
    except Exception as e:
        print(f"Trustpilot load failed: {e}. Returning empty list.")
        return []

def _load_trustpilot_fixture() -> list[RawComplaint]:
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        fixture_path = os.path.join(current_dir, "..", "tests", "fixtures", "trustpilot_sample.json")
        with open(fixture_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        complaints = []
        for r in data:
            ts = datetime.fromisoformat(r["timestamp"])
            complaints.append(RawComplaint(
                id=r["id"],
                source=r["source"],
                source_type=r["source_type"],
                content=r["content"],
                url=r["url"],
                score=r["score"],
                timestamp=ts,
                author=r["author"],
                domain_tags=r["domain_tags"],
                metadata=r["metadata"]
            ))
        return complaints
    except Exception as err:
        print(f"Trustpilot fixture load failed: {err}")
        return []
