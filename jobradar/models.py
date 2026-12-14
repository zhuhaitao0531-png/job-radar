from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class Lead:
    """One job, project or bounty from any source, in a common shape."""

    id: str                 # globally unique, prefixed by source ("fl-123")
    source: str             # human-readable source name
    title: str
    url: str
    description: str = ""
    budget_text: str = ""   # as shown to the user, e.g. "≈$50-250 (fixed)"
    budget_usd_max: float = 0.0
    competition: int | None = None  # bids or comments; None when unknown
    posted: str = ""        # ISO date or "MM-DD HH:MM"
    tags: list[str] = field(default_factory=list)
    # filled in by the scorer
    score: int = 0
    hits: list[str] = field(default_factory=list)
    is_new: bool = True

    @property
    def text(self) -> str:
        return " ".join([self.title, self.description, " ".join(self.tags)])

    def to_dict(self) -> dict:
        return asdict(self)
