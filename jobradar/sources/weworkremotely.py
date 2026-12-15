"""We Work Remotely programming-jobs RSS feed. Keeps posts that mention contract/freelance/part-time."""
from __future__ import annotations

import xml.etree.ElementTree as ET

from ..models import Lead
from ._util import CONTRACT, clean

NAME = "weworkremotely"
FEEDS = [
    "https://weworkremotely.com/categories/remote-programming-jobs.rss",
    "https://weworkremotely.com/categories/remote-back-end-programming-jobs.rss",
    "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss",
]


def fetch(session, cfg: dict) -> list:
    return [{"xml": session.get_text(u)} for u in FEEDS]


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    leads = []
    root = ET.fromstring(payload["xml"])
    for item in root.iter("item"):
        title = item.findtext("title", "")
        desc = clean(item.findtext("description", ""), 2000)
        jtype = item.findtext("type", "") or ""
        if not CONTRACT.search(f"{title} {jtype} {desc[:600]}"):
            continue
        link = item.findtext("link", "") or item.findtext("guid", "")
        leads.append(Lead(
            id=f"wwr-{link.rstrip('/').rsplit('/', 1)[-1]}",
            source="WeWorkRemotely",
            title=title,
            url=link,
            description=desc,
            posted=(item.findtext("pubDate", "") or "")[5:16],
            tags=[jtype, item.findtext("category", "") or ""],
        ))
    return leads
