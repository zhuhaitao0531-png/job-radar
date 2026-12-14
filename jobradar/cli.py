"""Command line entry point: `jobradar scan ...`."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

from . import __version__
from .config import load_config
from .http import PoliteSession
from .report import to_csv, to_json, to_markdown
from .scoring import Scorer, rank_key
from .sources import ALL
from .store import SeenStore


def collect(cfg: dict, only: list[str] | None, fixtures: Path | None, log=print) -> list:
    """Fetch (or load recorded fixtures) and parse every enabled source; dedupe by id."""
    session = None if fixtures else PoliteSession()
    leads, ids = [], set()
    for name, mod in ALL.items():
        scfg = cfg.get("sources", {}).get(name, {})
        if only and name not in only:
            continue
        if not only and not scfg.get("enabled", True):
            continue
        try:
            if fixtures:
                f = fixtures / f"{name}.json"
                payloads = [json.loads(f.read_text(encoding="utf-8"))] if f.exists() else []
            else:
                payloads = mod.fetch(session, scfg)
        except Exception as e:  # one broken source must not kill the scan
            log(f"[warn] {name}: {e}", file=sys.stderr)
            continue
        n = 0
        for payload in payloads:
            for lead in mod.parse(payload, scfg):
                if lead.id not in ids:
                    ids.add(lead.id)
                    leads.append(lead)
                    n += 1
        log(f"[info] {name}: {n} leads", file=sys.stderr)
    return leads


def cmd_scan(args) -> int:
    cfg = load_config(args.config)
    if args.min_score is not None:
        cfg["min_score"] = args.min_score
    scorer = Scorer(cfg)
    leads = collect(cfg, args.sources, Path(args.fixtures) if args.fixtures else None)
    for l in leads:
        scorer.score(l)
    store = SeenStore(args.seen) if args.seen else None
    if store:
        store.mark(leads)
    matched = sorted((l for l in leads if l.score >= scorer.min_score), key=rank_key, reverse=True)
    good = matched[: args.limit]
    when = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    body = {"md": lambda: to_markdown(good, len(leads), when, matched=len(matched)),
            "json": lambda: to_json(good),
            "csv": lambda: to_csv(good)}[args.format]()
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(body, encoding="utf-8")
        print(f"[info] wrote {args.out}: {len(good)} of {len(leads)} leads", file=sys.stderr)
    else:
        sys.stdout.write(body)
    if store:
        store.save(leads)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="jobradar", description="Rank public freelance leads against your skills.")
    p.add_argument("--version", action="version", version=f"job-radar {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="fetch, score and report leads")
    s.add_argument("--config", help="TOML file overriding the bundled defaults")
    s.add_argument("--sources", nargs="+", choices=sorted(ALL), help="only these sources")
    s.add_argument("--format", choices=["md", "json", "csv"], default="md")
    s.add_argument("--out", help="write the report here instead of stdout")
    s.add_argument("--seen", help="JSONL file remembering reported ids; marks new leads with ★")
    s.add_argument("--min-score", type=int, help="override min_score from config")
    s.add_argument("--limit", type=int, default=80, help="max leads in the report")
    s.add_argument("--fixtures", help="read <source>.json payloads from this folder instead of the network")
    s.set_defaults(func=cmd_scan)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
