"""Jobicy public remote-jobs API (developer industry). Keeps contract, freelance and part-time roles."""
from __future__ import annotations

import re

from ..models import Lead
from ._util import as_list, clean

NAME = "jobicy"
URL = "https://jobicy.com/api/v2/remote-jobs"
_KEEP = re.compile(r"contract|freelance|part.?time", re.I)


def fetch(session, cfg: dict) -> list:
    return [session.get_json(URL, count=50, industry="dev")]


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    for j in payload.get("jobs", []):
        types = as_list(j.get("jobType"))
        if not any(_KEEP.search(t) for t in types):
            continue
        lo, hi = j.get("salaryMin") or j.get("annualSalaryMin"), j.get("salaryMax") or j.get("annualSalaryMax")
        cur = j.get("salaryCurrency") or ""
        leads.append(Lead(
            id=f"jcy-{j['id']}",
            source="Jobicy",
            title=f"{j.get('companyName', '')}: {j.get('jobTitle', '')}",
            url=j.get("url", ""),
            description=clean(j.get("jobDescription") or j.get("jobExcerpt"), 2000),
            budget_text=f"{lo}-{hi} {cur}".strip() if hi else "",
            posted=(j.get("pubDate") or "")[:10],
            tags=types + as_list(j.get("jobIndustry")),
        ))
    return leads
