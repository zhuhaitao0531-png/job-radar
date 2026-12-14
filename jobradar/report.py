from __future__ import annotations

import csv
import io
import json

from .models import Lead


def _cell(s: str, n: int = 80) -> str:
    s = s.replace("|", "/").replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def to_markdown(leads: list[Lead], total: int, when: str, top_details: int = 10,
                matched: int | None = None) -> str:
    new = sum(l.is_new for l in leads)
    matched = len(leads) if matched is None else matched
    shown = f" Showing the top {len(leads)}." if matched > len(leads) else ""
    lines = [
        f"# job-radar report {when}",
        "",
        f"Scanned {total} leads; {matched} match your skills.{shown} New in this list: {new}.",
        "",
        "| Score | New | Source | Lead | Budget | Bids/comments | Posted | Matched |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for l in leads:
        comp = "-" if l.competition is None else str(l.competition)
        lines.append(f"| {l.score} | {'★' if l.is_new else ''} | {l.source} | [{_cell(l.title)}]({l.url}) | "
                     f"{l.budget_text or '-'} | {comp} | {l.posted} | {', '.join(l.hits)} |")
    if top_details and leads:
        lines += ["", f"## Top {min(top_details, len(leads))} in detail", ""]
        for l in leads[:top_details]:
            lines += [f"### [{l.title}]({l.url})",
                      f"{l.source} · {l.budget_text or 'budget not stated'} · competition: "
                      f"{'-' if l.competition is None else l.competition}",
                      "", f"> {_cell(l.description, 400)}", ""]
    return "\n".join(lines) + "\n"


def to_json(leads: list[Lead]) -> str:
    return json.dumps([l.to_dict() for l in leads], ensure_ascii=False, indent=2)


def to_csv(leads: list[Lead]) -> str:
    buf = io.StringIO()
    cols = ["score", "is_new", "source", "title", "url", "budget_text", "budget_usd_max", "competition", "posted", "hits"]
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for l in leads:
        row = l.to_dict()
        row["hits"] = ";".join(l.hits)
        w.writerow(row)
    return buf.getvalue()
