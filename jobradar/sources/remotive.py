"""Remotive public remote-jobs API. Keeps contract, freelance and part-time roles.

Remotive asks API users to link back to the job on remotive.com; every lead does.
"""
from __future__ import annotations

from ..models import Lead
from ._util import clean

NAME = "remotive"
URL = "https://remotive.com/api/remote-jobs"
KEEP = {"contract", "freelance", "part_time"}


def fetch(session, cfg: dict) -> list:
    return [session.get_json(URL)]


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    for j in payload.get("jobs", []):
        if j.get("job_type") not in KEEP:
            continue
        leads.append(Lead(
            id=f"rmt-{j['id']}",
            source="Remotive",
            title=f"{j.get('company_name', '').strip()}: {j.get('title', '')}",
            url=j.get("url", ""),
            description=clean(j.get("description"), 2000),
            budget_text=(j.get("salary") or "").strip(),
            posted=(j.get("publication_date") or "")[:10],
            tags=list(j.get("tags") or []) + [j.get("job_type", ""), j.get("category", "")],
        ))
    return leads
