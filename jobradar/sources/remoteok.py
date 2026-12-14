"""RemoteOK public API. Keeps only contract/freelance/part-time developer roles.

RemoteOK's API terms ask you to link back to them as the source; reports do (each lead links to remoteok.com).
"""
from __future__ import annotations

import html
import re

from ..models import Lead

NAME = "remoteok"
URL = "https://remoteok.com/api"
_CONTRACT = re.compile(r"contract|freelance|part.?time", re.I)
_DEV = re.compile(r"engineer|developer|programmer", re.I)


def fetch(session, cfg: dict) -> list:
    return [session.get_json(URL)]


def parse(payload: list, cfg: dict | None = None) -> list[Lead]:
    leads = []
    for j in payload:
        if "id" not in j:  # first element is the legal notice
            continue
        desc = html.unescape(re.sub(r"<[^>]+>", " ", j.get("description", "")))
        text = f"{j.get('position', '')} {' '.join(j.get('tags', []))} {desc}"
        if not (_CONTRACT.search(text) and _DEV.search(j.get("position", ""))):
            continue
        lo, hi = j.get("salary_min") or 0, j.get("salary_max") or 0
        leads.append(Lead(
            id=f"rok-{j['id']}",
            source="RemoteOK",
            title=f"{j.get('company', '')}: {j.get('position', '')}",
            url=j.get("url", ""),
            description=re.sub(r"\s+", " ", desc).strip(),
            budget_text=f"${lo:,}-{hi:,}/yr" if hi else "",
            competition=None,
            posted=(j.get("date") or "")[:10],
            tags=list(j.get("tags", [])),
        ))
    return leads
