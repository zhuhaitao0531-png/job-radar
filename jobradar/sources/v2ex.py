"""V2EX nodes via the public v1 API: outsourcing (外包), jobs (酷工作) and remote.

The jobs node is mostly full-time hiring, so it keeps only posts that mention
outsourcing, part-time, remote or freelance work.
"""
from __future__ import annotations

import datetime as dt

from ..models import Lead
from ._util import CONTRACT, clean

NAME = "v2ex"
URL = "https://www.v2ex.com/api/topics/show.json"
ALWAYS = {"outsourcing"}


def fetch(session, cfg: dict) -> list:
    return [{"node": n, "topics": session.get_json(URL, node_name=n)} for n in cfg.get("nodes", ["outsourcing"])]


def parse(payload: dict, cfg: dict | None = None) -> list[Lead]:
    node = payload.get("node", "")
    leads = []
    for t in payload.get("topics", []):
        text = f"{t.get('title', '')} {t.get('content', '')}"
        if node not in ALWAYS and not CONTRACT.search(text):
            continue
        created = t.get("created")
        leads.append(Lead(
            id=f"v2-{t['id']}",
            source=f"V2EX/{node}",
            title=clean(t.get("title")),
            url=t.get("url", ""),
            description=clean(t.get("content"), 2000),
            competition=int(t["replies"]) if str(t.get("replies", "")).isdigit() else None,
            posted=dt.datetime.fromtimestamp(int(created), dt.timezone.utc).strftime("%Y-%m-%d") if created else "",
            tags=[node],
        ))
    return leads
