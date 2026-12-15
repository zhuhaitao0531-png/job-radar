"""Himalayas public jobs feed. Keeps Contractor and Part Time roles."""
from __future__ import annotations

import hashlib

from ..models import Lead
from ._util import as_list, clean

NAME = "himalayas"
URL = "https://himalayas.app/jobs/api"
KEEP = {"Contractor", "Part Time", "Freelance", "Temporary"}


def fetch(session, cfg: dict) -> list:
    out, cursor = [], None
    for _ in range(cfg.get("pages", 5)):
        params = {"limit": 20}
        if cursor:
            params["cursor"] = cursor
        page = session.get_json(URL, **params)
        out.append(page)
        cursor = page.get("nextCursor")
        if not cursor:
            break
    return out


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    for j in payload.get("jobs", []):
        if j.get("employmentType") not in KEEP:
            continue
        lo, hi, cur = j.get("minSalary"), j.get("maxSalary"), j.get("currency") or ""
        key = j.get("guid") or j.get("applicationLink") or f"{j.get('companyName')}|{j.get('title')}"
        leads.append(Lead(
            id=f"him-{hashlib.sha1(key.encode()).hexdigest()[:12]}",
            source="Himalayas",
            title=f"{j.get('companyName', '')}: {j.get('title', '')}",
            url=j.get("applicationLink") or j.get("guid") or "",
            description=clean(j.get("description") or j.get("excerpt"), 2000),
            budget_text=f"{lo}-{hi} {cur}/{j.get('salaryPeriod', '')}" if hi else "",
            posted=str(j.get("pubDate") or "")[:10],
            tags=[j.get("employmentType", "")] + as_list(j.get("categories")),
        ))
    return leads
