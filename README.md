# job-radar

[中文说明](README.zh-CN.md)

Stop scrolling ten freelance sites. `job-radar` reads their **public APIs**, scores every lead against the skills *you* list, and gives you one ranked report: best fit, least competition and biggest budget first.

```
$ jobradar scan --seen seen.jsonl --out report.md
[info] freelancer: 439 leads
[info] remoteok: 7 leads
[info] remotive: 6 leads
[info] jobicy: 4 leads
[info] himalayas: 20 leads
[info] weworkremotely: 38 leads
[info] hn_freelance: 0 leads
[info] v2ex: 22 leads
[info] eleduck: 86 leads
[info] github: 11 leads
[info] wrote report.md: 150 of 623 leads
```

| Score | New | Source | Lead | Budget | Bids/comments | Matched |
|---|---|---|---|---|---|---|
| 14 | ★ | Freelancer | Python web scraper for hotel prices | ≈$100-250 (fixed) | 12 | scraping, python-go |
| 13 | ★ | RemoteOK | Acme: Contract Backend Developer | $60,000-90,000/yr | - | scraping, backend-api |
| 11 | ★ | GitHub bounty | [$200] Add CLI export command | $200 | 2 | cli, backend-api |

(Generated from the test fixtures, see [examples/sample-report.md](examples/sample-report.md).)

## Sources

| Source | What it reads | Notes |
|---|---|---|
| Freelancer.com | active projects API | 38 default queries; budgets converted to USD with the API's own exchange rate |
| RemoteOK | public jobs API | contract / freelance / part-time developer roles only |
| Remotive | public remote-jobs API | contract, freelance, part-time |
| Jobicy | public remote-jobs API (dev) | contract, freelance, part-time |
| Himalayas | public jobs feed | Contractor and Part Time roles |
| We Work Remotely | programming RSS feeds | posts that mention contract / freelance / part-time |
| Hacker News | monthly "Freelancer? Seeking freelancer?" thread | only SEEKING FREELANCER posts (people hiring) |
| V2EX | `outsourcing` and `jobs` nodes | Chinese dev community; jobs node filtered to outsourcing/part-time |
| Eleduck (电鸭) | job-post categories | Chinese remote-work community |
| GitHub | issues labelled `bounty` | drops point/token bounties and anything under $50 cash |

Adding a source is one file in `jobradar/sources/` with a `fetch()` (network) and a pure `parse()` (testable offline).

## Install

```bash
pip install git+https://github.com/zhuhaitao0531-png/job-radar
# or, from a clone:
pip install -e ".[dev]"
```

Python 3.11+, one dependency (`requests`).

## Usage

```bash
jobradar scan                                   # Markdown report to stdout
jobradar scan --format json --out leads.json    # also: csv
jobradar scan --sources freelancer eleduck      # pick sources
jobradar scan --seen seen.jsonl                 # remember reported leads; ★ marks new ones
jobradar scan --config my.toml --min-score 8    # your own skills and threshold
jobradar scan --fixtures tests/fixtures         # offline, from recorded payloads
```

Run it from cron or Task Scheduler with `--seen` and you get a daily "what's new for me" list.

## Make it yours

Copy [`jobradar/default_config.toml`](jobradar/default_config.toml) to `my.toml` and edit:

- `[[skills]]`: regex, weight and label for each thing you can do (the default profile has 21 groups, from scraping and AI agents to WordPress, Excel/VBA and Flutter). A match in the title counts twice.
- `core_pattern`: the title must hit this, which keeps generic posts out.
- `avoid_pattern`: drop work you won't take: design, sales, people advertising themselves ("SEEKING WORK", "[个人接单]"), and rule-breaking jobs such as CAPTCHA/Cloudflare bypass, view or follower boosting, auto-bidding bots, gambling, or harvesting personal contact details.
- `[sources.*]`: search queries, pages, minimum bounty.

Ranking = `score × 6 − competition × 0.3 + budget/100 + 5 if new − age penalty`; a post older than 2 days with 100+ bids sinks hard, because early proposals are the ones that get read (see `scoring.rank_key`).

## Being a good citizen

- Public, unauthenticated endpoints only. No logins, no scraping behind walls, no CAPTCHA solving.
- At least 1.2 s between requests, with retries and back-off; GitHub search waits 7 s unless you set a read-only `GITHUB_TOKEN`.
- It never applies, bids or messages anyone. It only tells you where to look.
- RemoteOK asks for attribution: every lead links back to remoteok.com.

## Development

```bash
pip install -e ".[dev]"
pytest -q        # 22 offline tests, every source has a fixture, no network needed
```

Layout: `sources/` (one module per site) → `models.Lead` (common shape) → `scoring.Scorer` → `report` (md/json/csv), with `store.SeenStore` for new-lead tracking and `cli` tying them together.

Built with AI-assisted development (Claude). MIT licensed.
