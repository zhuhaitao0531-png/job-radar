import json
from pathlib import Path

import pytest

from jobradar import cli
from jobradar.config import load_config
from jobradar.models import Lead
from jobradar.scoring import Scorer, rank_key
from jobradar.sources import eleduck, freelancer, github, remoteok
from jobradar.store import SeenStore

FIX = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


@pytest.fixture
def cfg():
    return load_config()


# --- parsers -------------------------------------------------------------

def test_freelancer_converts_budget_to_usd():
    leads = {l.id: l for l in freelancer.parse(load("freelancer"))}
    assert leads["fl-1001"].budget_usd_max == 250
    assert leads["fl-1002"].budget_usd_max == 120  # 10000 INR * 0.012
    assert leads["fl-1002"].budget_text.startswith("≈$24-120")
    assert leads["fl-1001"].competition == 12
    assert "Web Scraping" in leads["fl-1001"].tags


def test_remoteok_keeps_only_contract_developer_roles():
    leads = remoteok.parse(load("remoteok"))
    assert [l.id for l in leads] == ["rok-r1"]
    assert leads[0].budget_text == "$60,000-90,000/yr"


def test_eleduck_parses_posts():
    leads = eleduck.parse(load("eleduck"))
    assert {l.id for l in leads} == {"ed-abc", "ed-def"}
    assert leads[0].competition == 7


def test_github_drops_token_and_tiny_bounties():
    leads = github.parse(load("github"), {"min_usd": 50})
    assert [l.id for l in leads] == ["gh-9001"]
    assert leads[0].budget_usd_max == 200


# --- scoring -------------------------------------------------------------

def test_scorer_rewards_matching_skills(cfg):
    s = Scorer(cfg)
    lead = s.score(Lead(id="x", source="t", title="Python web scraper", url="",
                        description="scrape prices and expose a REST API"))
    assert lead.score >= 10
    assert "scraping" in lead.hits and "backend-api" in lead.hits


def test_scorer_requires_core_skill_in_title(cfg):
    lead = Scorer(cfg).score(Lead(id="x", source="t", title="Logo design", url="", description="python scraper"))
    assert lead.score == 0


def test_scorer_drops_avoided_work(cfg):
    lead = Scorer(cfg).score(Lead(id="x", source="t", title="Automation bot", url="", description="must bypass captcha"))
    assert lead.score == -1


def test_rank_prefers_less_competition():
    a = Lead(id="a", source="t", title="", url="", score=10, competition=5)
    b = Lead(id="b", source="t", title="", url="", score=10, competition=90)
    assert rank_key(a) > rank_key(b)


# --- store and CLI ---------------------------------------------------------

def test_seen_store_flags_only_new(tmp_path):
    store = SeenStore(tmp_path / "seen.jsonl")
    leads = [Lead(id="a", source="t", title="", url=""), Lead(id="b", source="t", title="", url="")]
    assert store.save(leads) == 2
    again = SeenStore(tmp_path / "seen.jsonl")
    fresh = [Lead(id="a", source="t", title="", url=""), Lead(id="c", source="t", title="", url="")]
    again.mark(fresh)
    assert [l.is_new for l in fresh] == [False, True]


def test_cli_scan_offline_json(tmp_path, capsys):
    out = tmp_path / "r.json"
    rc = cli.main(["scan", "--fixtures", str(FIX), "--format", "json", "--out", str(out),
                   "--seen", str(tmp_path / "seen.jsonl")])
    assert rc == 0
    rows = json.loads(out.read_text(encoding="utf-8"))
    ids = [r["id"] for r in rows]
    assert "fl-1001" in ids and "ed-abc" in ids and "gh-9001" in ids
    assert "fl-1003" not in ids  # logo design
    assert "fl-1004" not in ids  # captcha bypass
    assert rows == sorted(rows, key=lambda r: -rank_key(Lead(**r)))


def test_cli_markdown_report(capsys):
    assert cli.main(["scan", "--fixtures", str(FIX), "--sources", "freelancer"]) == 0
    md = capsys.readouterr().out
    assert md.startswith("# job-radar report")
    assert "Python web scraper for hotel prices" in md
