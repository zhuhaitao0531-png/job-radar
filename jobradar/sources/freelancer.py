"""Freelancer.com public projects API (no login needed for reading active projects)."""
from __future__ import annotations

import datetime as dt
import re

from ..models import Lead

NAME = "freelancer"
URL = "https://www.freelancer.com/api/projects/0.1/projects/active/"


def fetch(session, cfg: dict) -> list:
    out = []
    for q in cfg.get("queries", []):
        out.append(session.get_json(URL, limit=cfg.get("per_query", 30), query=q, job_details="true",
                                    full_description="true", sort_field="time_updated"))
    return out


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    for p in (payload.get("result") or {}).get("projects", []):
        budget = p.get("budget") or {}
        cur = p.get("currency") or {}
        rate = cur.get("exchange_rate") or 1  # to USD
        lo = round((budget.get("minimum") or 0) * rate)
        hi = round((budget.get("maximum") or budget.get("minimum") or 0) * rate)
        bids = (p.get("bid_stats") or {}).get("bid_count")
        ts = p.get("time_submitted")
        desc = p.get("description") or p.get("preview_description") or ""
        leads.append(Lead(
            id=f"fl-{p['id']}",
            source="Freelancer",
            title=p["title"],
            url=f"https://www.freelancer.com/projects/{p['seo_url']}",
            description=re.sub(r"\s+", " ", desc).strip(),
            budget_text=f"≈${lo}-{hi} ({p.get('type', '')})",
            budget_usd_max=hi,
            competition=bids,
            posted=dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d") if ts else "",
            tags=[j["name"] for j in p.get("jobs", [])],
        ))
    return leads
