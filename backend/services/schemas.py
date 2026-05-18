"""
Shared data schemas for PainMap backend.
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional

@dataclass
class RawComplaint:
    """Raw complaint data from any source."""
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
    
    def to_dict(self):
        """Convert to dictionary with datetime serialization."""
        d = asdict(self)
        d['timestamp'] = self.timestamp.isoformat()
        return d
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create from dictionary with datetime parsing."""
        if isinstance(data['timestamp'], str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


@dataclass
class PainTheme:
    """Clustered pain theme from analysis."""
    theme_id: str
    title: str
    description: str
    complaint_count: int
    severity: str  # "high" | "medium" | "low"
    sample_complaints: list[str]
    dominant_source: str
    
    def to_dict(self):
        return asdict(self)


@dataclass
class Contradiction:
    """Detected contradiction between sources."""
    detected: bool
    statement_a: Optional[str] = None
    statement_b: Optional[str] = None
    source_a: Optional[str] = None
    source_b: Optional[str] = None
    credibility_a: Optional[float] = None
    credibility_b: Optional[float] = None
    resolution: Optional[str] = None
    resolution_type: Optional[str] = None  # "geographic_gap" | "temporal_gap" | "demographic_gap" | "no_conflict"
    
    def to_dict(self):
        return asdict(self)


@dataclass
class ProductBrief:
    """Generated product brief."""
    name: str
    tagline: str
    problem: str
    persona: str
    core_features: list[str]
    tech_stack: str
    mvp_timeline: str
    sdg_badge: str
    
    def to_dict(self):
        return asdict(self)
