from __future__ import annotations

import datetime as dt
import re

from .models import Lead


class Scorer:
    """Scores a lead by how well it matches the configured skill groups.

    - The title must match `core_pattern`, otherwise score is 0.
    - Any match of `avoid_pattern` gives -1 (dropped).
    - Each skill group adds its weight once for the full text and once more
      when it also appears in the title.
    """

    def __init__(self, cfg: dict):
        self.core = re.compile(cfg["core_pattern"], re.I)
        self.avoid = re.compile(cfg["avoid_pattern"], re.I)
        self.skills = [(s["label"], re.compile(s["pattern"], re.I), int(s["weight"])) for s in cfg["skills"]]
        self.min_score = int(cfg.get("min_score", 4))

    def score(self, lead: Lead) -> Lead:
        title, text = lead.title, lead.text
        if not self.core.search(title):
            lead.score, lead.hits = 0, []
        elif self.avoid.search(text):
            lead.score, lead.hits = -1, []
        else:
            lead.hits = [label for label, rx, _ in self.skills if rx.search(text)]
            lead.score = sum(w for _, rx, w in self.skills if rx.search(text)) + \
                sum(w for _, rx, w in self.skills if rx.search(title))
        return lead


def age_days(lead: Lead, today: dt.date | None = None) -> float | None:
    try:
        posted = dt.date.fromisoformat(lead.posted[:10])
    except (ValueError, TypeError):
        return None
    return ((today or dt.date.today()) - posted).days


def rank_key(lead: Lead, today: dt.date | None = None) -> float:
    """Higher is better: fit first, then less competition, more budget, freshness.

    Early proposals get read; a post older than 2 days with 100+ bids is mostly
    decided already, so it sinks.
    """
    comp = lead.competition if lead.competition is not None else 10
    age = age_days(lead, today)
    stale = 15 if (age is not None and age > 2 and comp >= 100) else 0
    old = min(age, 14) * 0.5 if age is not None and age > 2 else 0
    return (lead.score * 6
            - min(comp, 100) * 0.3
            + min(lead.budget_usd_max, 2000) / 100
            + (5 if lead.is_new else 0)
            - stale - old)
