"""
Trustpilot/G2 review fetcher.
Uses fixture-first approach for demo stability.
"""
import json
from pathlib import Path
from datetime import datetime
from .schemas import RawComplaint

def fetch_competitor_reviews(domain: str) -> list[RawComplaint]:
    """
    Fetch competitor reviews from Trustpilot.
    Fixture-first approach for demo reliability.
    """
    try:
        return _load_fixture()
    except Exception as e:
        print(f"⚠️  Trustpilot fixture load failed: {e}")
        return []


def _load_fixture() -> list[RawComplaint]:
    """Load fixture data (primary mode)."""
    fixture_path = Path(__file__).parent.parent / "tests" / "fixtures" / "trustpilot_sample.json"
    
    try:
        with open(fixture_path) as f:
            data = json.load(f)
        
        complaints = []
        for item in data:
            # Convert timestamp string back to datetime
            if isinstance(item.get('timestamp'), str):
                item['timestamp'] = datetime.fromisoformat(item['timestamp'])
            complaints.append(RawComplaint(**item))
        
        print(f"✓ Trustpilot: loaded {len(complaints)} reviews from fixture")
        return complaints
    except FileNotFoundError:
        print(f"⚠️  Trustpilot fixture not found, returning empty")
        return []
    except Exception as e:
        print(f"⚠️  Trustpilot fixture parse error: {e}")
        return []
