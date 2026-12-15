from __future__ import annotations

import html
import re

# Engagements a solo freelancer can take. Full-time permanent roles are dropped.
CONTRACT = re.compile(r"contract|freelance|part.?time|temporary|project.?based|外包|兼职|自由职业|按件|项目制|按单|私活", re.I)


def clean(s: str | None, limit: int | None = None) -> str:
    """Strip HTML tags and entities, collapse whitespace."""
    s = html.unescape(re.sub(r"<[^>]+>", " ", html.unescape(s or "")))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit] if limit else s


def as_list(v) -> list[str]:
    if v is None:
        return []
    if isinstance(v, list):
        return [str(x) for x in v]
    return [str(v)]
