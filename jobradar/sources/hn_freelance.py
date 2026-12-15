"""Hacker News monthly "Ask HN: Freelancer? Seeking freelancer?" thread.

Finds the newest thread from the official `whoishiring` account (HN Firebase API),
then reads its comments via the Algolia HN API. Only "SEEKING FREELANCER" posts
(people who want to hire) are kept; freelancers advertising themselves are skipped.
"""
from __future__ import annotations

import re

from ..models import Lead
from ._util import clean

NAME = "hn_freelance"
USER = "https://hacker-news.firebaseio.com/v0/user/whoishiring.json"
ITEM = "https://hacker-news.firebaseio.com/v0/item/{}.json"
ALGOLIA = "https://hn.algolia.com/api/v1/items/{}"
_SEEKING = re.compile(r"^\s*seeking\s+freelancer", re.I)


def fetch(session, cfg: dict) -> list:
    for sid in session.get_json(USER).get("submitted", [])[:6]:
        story = session.get_json(ITEM.format(sid)) or {}
        if "freelancer" in (story.get("title") or "").lower():
            return [session.get_json(ALGOLIA.format(sid))]
    return []


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    thread = payload.get("title", "")
    for c in payload.get("children", []):
        text = clean(c.get("text"))
        if not _SEEKING.match(text):
            continue
        body = _SEEKING.sub("", text).lstrip(" |:-")
        first = re.split(r"(?<=[.!?])\s|\s\|\s", body, maxsplit=1)[0][:120]
        leads.append(Lead(
            id=f"hn-{c['id']}",
            source="HN freelance",
            title=f"Seeking freelancer: {first}",
            url=f"https://news.ycombinator.com/item?id={c['id']}",
            description=body[:2000],
            posted=(c.get("created_at") or "")[:10],
            tags=[thread],
        ))
    return leads
