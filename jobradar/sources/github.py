"""GitHub issues labelled `bounty`, open and unassigned, via the public search API.

Many "bounty" repos pay in points or tokens, or exist to farm activity. Only
issues that state a cash amount of at least `min_usd` are kept.
"""
from __future__ import annotations

import os
import re

from ..models import Lead

NAME = "github"
URL = "https://api.github.com/search/issues"
_AMOUNT = re.compile(r"\$\s?([\d,]+)")
_JUNK = re.compile(r"USDC|escrow|airdrop|\bMRG\b|\btoken\b", re.I)


def fetch(session, cfg: dict) -> list:
    # Unauthenticated search allows ~10 requests/minute; a token (env GITHUB_TOKEN,
    # read-only, never logged) raises that to 30/minute.
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else None
    gap = 2.5 if token else 7.0
    return [session.get_json(URL, min_interval=gap, headers=headers,
                             q=f"label:bounty state:open is:issue no:assignee {q}",
                             sort="created", order="desc", per_page=30)
            for q in cfg.get("queries", [])]


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    min_usd = (cfg or {}).get("min_usd", 50)
    leads = []
    for it in payload.get("items", []):
        labels = [l["name"] for l in it.get("labels", [])]
        head = it["title"] + " " + " ".join(labels)
        if _JUNK.search(head):
            continue
        m = _AMOUNT.search(head)
        usd = int(m.group(1).replace(",", "")) if m else 0
        if usd < min_usd:
            continue
        leads.append(Lead(
            id=f"gh-{it['id']}",
            source="GitHub bounty",
            title=it["title"],
            url=it["html_url"],
            description=re.sub(r"\s+", " ", (it.get("body") or "")[:2000]).strip(),
            budget_text=f"${usd:,}",
            budget_usd_max=usd,
            competition=it.get("comments"),
            posted=(it.get("created_at") or "")[:10],
            tags=labels,
        ))
    return leads
