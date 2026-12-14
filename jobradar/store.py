from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from .models import Lead


class SeenStore:
    """Append-only JSONL file of lead ids already reported, so reruns flag only new leads."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.ids: set[str] = set()
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.ids.add(json.loads(line)["id"])

    def mark(self, leads: list[Lead]) -> None:
        for lead in leads:
            lead.is_new = lead.id not in self.ids

    def save(self, leads: list[Lead]) -> int:
        new = [l for l in leads if l.id not in self.ids]
        if not new:
            return 0
        self.path.parent.mkdir(parents=True, exist_ok=True)
        now = dt.datetime.now().isoformat(timespec="minutes")
        with self.path.open("a", encoding="utf-8") as f:
            for l in new:
                f.write(json.dumps({"id": l.id, "source": l.source, "title": l.title, "url": l.url,
                                    "score": l.score, "first_seen": now}, ensure_ascii=False) + "\n")
                self.ids.add(l.id)
        return len(new)
