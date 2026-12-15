import datetime as dt
import json
from pathlib import Path

from jobradar.config import load_config
from jobradar.models import Lead
from jobradar.scoring import Scorer, rank_key
from jobradar.sources import ALL, himalayas, hn_freelance, jobicy, remotive, v2ex, weworkremotely

FIX = Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


def test_every_source_has_a_fixture_and_parses():
    for name, mod in ALL.items():
        leads = mod.parse(load(name), load_config()["sources"].get(name, {}))
        assert leads, f"{name} parsed nothing from its fixture"
        assert all(l.id and l.url and l.title for l in leads)


def test_remotive_keeps_contract_only():
    assert [l.id for l in remotive.parse(load("remotive"))] == ["rmt-11"]


def test_jobicy_keeps_contract_only():
    leads = jobicy.parse(load("jobicy"))
    assert [l.id for l in leads] == ["jcy-21"]
    assert leads[0].budget_text == "50-70 USD"


def test_himalayas_ids_are_stable():
    a = himalayas.parse(load("himalayas"))
    b = himalayas.parse(load("himalayas"))
    assert len(a) == 1 and a[0].id == b[0].id and a[0].id.startswith("him-")


def test_wwr_keeps_contract_posts():
    leads = weworkremotely.parse(load("weworkremotely"))
    assert [l.title for l in leads] == ["Acme: Freelance Django Developer"]
    assert leads[0].id == "wwr-acme-freelance-django-developer"


def test_hn_keeps_only_seeking_freelancer():
    leads = hn_freelance.parse(load("hn_freelance"))
    assert [l.id for l in leads] == ["hn-501"]
    assert leads[0].title.startswith("Seeking freelancer: Remote")


def test_v2ex_jobs_node_filters_full_time():
    leads = v2ex.parse(load("v2ex"))
    assert [l.id for l in leads] == ["v2-601"]
    assert leads[0].competition == 5


def test_broad_profile_scores_non_scraping_work(cfg=None):
    s = Scorer(load_config())
    for title, desc in [("Build a WordPress plugin", "PHP plugin with REST API"),
                        ("Excel VBA dashboard", "automate monthly report"),
                        ("微信小程序后端开发", "Node.js API 和数据库"),
                        ("Flutter app bug fix", "fix crash in Android app")]:
        lead = s.score(Lead(id="x", source="t", title=title, url="", description=desc))
        assert lead.score >= 4, (title, lead.score)


def test_red_flag_jobs_are_dropped():
    s = Scorer(load_config())
    for title, desc in [("Telegram bot for post views", "boost post views and reactions"),
                        ("Scraper", "must overcome cloudflare capcha"),
                        ("Auto bid bot for Freelancer", "auto bid on projects")]:
        assert s.score(Lead(id="x", source="t", title=title, url="", description=desc)).score == -1


def test_stale_crowded_leads_sink():
    today = dt.date(2026, 12, 15)
    fresh = Lead(id="a", source="t", title="", url="", score=12, competition=120, posted="2026-12-15")
    stale = Lead(id="b", source="t", title="", url="", score=12, competition=120, posted="2026-12-08")
    assert rank_key(fresh, today) > rank_key(stale, today) + 15


def test_freelancers_advertising_themselves_are_dropped():
    s = Scorer(load_config())
    for title in ["[个人接单] AI 自动化 / API 集成开发", "SEEKING WORK | Python developer"]:
        assert s.score(Lead(id="x", source="t", title=title, url="", description="")).score == -1
