# BullBear Desk — Business Sketch

*Planning document. All figures are estimates/proposals for validation —
no sales, customers or revenue are claimed.*

## Unit economics sketch (per Pro user, monthly)

| Line | Estimate | Basis |
|---|---|---|
| Price (Pro) | $19–49 | Proposed tiers, see PITCH.md |
| Data cost | ~$0 | SEC EDGAR + public price APIs are free; respect their rate limits, cache per-ticker results (server already caches per session) |
| Compute | $0.20–1.00 | One analysis = 2 HTTP fetches + pandas math; runs on a $5–7 VPS or free Streamlit tier at demo scale |
| Optional LLM polish | $0.05–0.30 / memo | Only if the user supplies/uses the Claude hook; pass-through or Pro-gated |
| Support | Founder time | Community-led (Discord) at v1 scale |
| **Gross margin** | **~90%+** | Structural: the data layer is free by design |

Team tier ($149–299) is the margin engine: a 25-seat club workspace costs
barely more to serve than one Pro user because analyses are cached per
ticker, not per user.

## Cost structure

- **Fixed:** domain (~$12/yr), VPS or Streamlit Cloud (free → $7/mo),
  founder time. No data licences, no per-seat SaaS stack at v1.
- **Variable:** bandwidth/compute per uncached ticker run; optional LLM
  tokens if polish is offered on our key (gate it behind Pro).
- **Risk costs:** API changes (mitigate: multi-source data layer),
  rate-limit throttling (mitigate: caching + request pacing for EDGAR's
  10 req/s fair-access rule).

## Why the free-data choice is strategic

Bloomberg-class data licences are the usual moat *and* the usual
bankruptcy cause for retail-finance startups. EDGAR is the primary
source itself — the same filings the terminals repackage. Building on
primary sources keeps the consumer price point possible and makes every
number auditable by the user, which is the brand.

## Roadmap

**v1 (this repo)** — US tickers, annual EDGAR fundamentals, live prices,
5-category rubric, Bull/Bear/Risk debate, 4 scenarios, memo export
(MD/HTML), CLI + stdlib dashboard + Streamlit app, live case studies.

**v2** — Quarterly (10-Q) granularity and earnings-season refresh;
watchlists with scheduled re-scores and verdict-change alerts; forward
estimates from a free source or clearly-labelled community consensus;
user-tunable rubric weights ("house views"); PDF memo export;
Form 4 insider activity as a sixth evidence stream.

**v3** — Team workspaces (shared memos, comments, club branding);
non-US coverage (Companies House / ESEF filings); API access for
newsletter platforms; marketplace of community rubrics; backtesting of
rubric verdicts against subsequent returns, published honestly —
including where the rubric was wrong.

## Risks and honest counters

| Risk | Counter |
|---|---|
| "Not financial advice" boundary | Disclaimers on every surface; tooling framing; no personalised recommendations, no portfolio ingestion in v1. |
| Rubric saturation at extremes (scores cap 0–100) | v2: percentile scoring vs sector peers so a 100 requires beating peers, not just thresholds. |
| Platform dependence (Yahoo endpoint is unofficial) | Data layer isolated in `src/data.py`; Stooq/EDGAR-price fallbacks are a contained swap. |
| Commoditisation by LLM wrappers | Wedge is reproducibility + citations + workflow (memo, watchlist, team), not prose generation. |
