from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class RawComplaint:
    id: str
    source: str           # "reddit" | "hackernews" | "trustpilot" | "trends" | "mock_feed"
    source_type: str      # "unstructured" | "semi_structured" | "structured" | "realtime"
    content: str
    url: str
    score: int
    timestamp: datetime
    author: str
    domain_tags: list[str] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
