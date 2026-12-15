"""Eleduck (电鸭) remote-work community, outsourcing/part-time category, via its public API."""
from __future__ import annotations

import re

from ..models import Lead
from ._util import clean

NAME = "eleduck"
URL = "https://svc.eleduck.com/api/v1/posts"
CATEGORY_OUTSOURCE = 5


def fetch(session, cfg: dict) -> list:
    # 5 = community job posts (incl. outsourcing/part-time), 22 = curated job picks
    return [session.get_json(URL, page=p, category=c)
            for c in cfg.get("categories", [CATEGORY_OUTSOURCE])
            for p in range(1, cfg.get("pages", 2) + 1)]


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    for p in payload.get("posts", []):
        leads.append(Lead(
            id=f"ed-{p['id']}",
            source="Eleduck",
            title=clean(p["title"]),
            url=f"https://eleduck.com/posts/{p['id']}",
            description=re.sub(r"\s+", " ", p.get("summary") or "").strip(),
            budget_text="see post",
            competition=p.get("comments_count"),
            posted=(p.get("published_at") or "")[:10],
            tags=[t.get("name", "") for t in (p.get("tags") or [])],
        ))
    return leads
