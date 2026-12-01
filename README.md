# 🐂🐻 BullBear Desk — Investment-Committee Debate Engine

**Hype is free. A stress-tested thesis shouldn't be.**

BullBear Desk takes any US ticker, pulls **real** SEC EDGAR fundamentals and
live prices, and produces what a professional investment committee produces:
a structured **Bull vs Bear debate**, a **Risk Officer's note**, a judge's
**scored verdict** across 5 weighted categories, **scenario stress tests**,
and an **exportable committee memo** (Markdown + HTML) — in minutes, with
every single argument citing the computed metric behind it. No vibes, no
hallucinated numbers, no API keys.

> Research tooling, **not financial advice**. See limitations below.

## Live case studies (run 2026-12-01, real data)

| | AAPL | NVDA |
|---|---|---|
| Verdict | **BULL — 63.6/100** (confidence 56%) | **BULL — 62.1/100** (confidence 53%) |
| Close (2026-11-30) | $354.00 | $152.55 |
| Revenue (latest FY, EDGAR) | $478.83bn, +15.06% YoY | $215.94bn, +65.47% YoY |
| Net margin | 27.6% | 55.6% |
| P/E | 39.4× | 31.1× |
| Strongest pillar | Quality 92.0 | Growth 100.0 |
| Weakest pillar | Valuation 23.6 | Momentum 15.9 |
| Stress headline | Earnings miss → 55.8, verdict flips to NEUTRAL | Rate shock → 59.2, verdict flips to NEUTRAL |

Full memos: [`case_studies/AAPL-memo.md`](case_studies/AAPL-memo.md) ·
[`case_studies/NVDA-memo.md`](case_studies/NVDA-memo.md)

## Why it's different from asking a chatbot

A generic LLM answer about a stock is fluent, unsourced and unreproducible.
BullBear Desk is the opposite: a **deterministic rubric** (published in
`src/scoring.py`) scores Growth (25%), Quality (25%), Valuation (20%),
Momentum (15%) and Balance-sheet risk (15%); the Bull, Bear and Risk Officer
may only argue from computed metrics, and every claim embeds its number.
Run it twice, get the same verdict. Disagree with the weights? Fork the
rubric — it's 40 lines.

## Quick start

```bash
pip install -r requirements.txt        # pandas (+ streamlit/networkx only for the web app)

python -m src.cli AAPL                 # live debate in your terminal
python -m src.cli NVDA --memo-dir out  # + committee memo (.md and .html)
python -m src.cli TSLA --json          # machine-readable full pack
python -m src.cli AAPL --offline       # labelled SAMPLE data, no network

PORT=8765 python3 server.py            # zero-install dashboard -> http://localhost:8765/?symbol=AAPL
streamlit run app.py                   # Streamlit version
```

**Deploy free on Streamlit Cloud:** push this repo, go to
share.streamlit.io → New app → select `bull-bear-desk`, main file `app.py`,
Deploy. No secrets or API keys required.

## Data sources (all free, no keys)

| Data | Source |
|---|---|
| Fundamentals (5-yr revenue, income, cash flow, balance sheet, EPS) | SEC EDGAR XBRL `companyfacts` API |
| Prices (≈2y daily: momentum, volatility, drawdown, 52-wk range) | Yahoo chart API |
| Valuation (P/E, P/S, P/B, FCF yield) | Computed: live price × EDGAR shares/fundamentals |

Offline or unreachable → a clearly labelled **SAMPLE** dataset. Sample
numbers are never presented as live.

## Architecture

```
src/data.py       EDGAR + Yahoo layer, annual-series parsing (full-year
                  durations only; most-recent tag series wins — filers
                  switch XBRL tags, and mixing eras wrecks margins)
src/metrics.py    every computed number the product cites
src/scoring.py    the judge: 5 weighted categories, published rubric
src/debate.py     Bull / Bear / Risk Officer — metric-cited arguments only
src/scenarios.py  earnings miss, multiple compression, bull case, hard landing
src/memo.py       committee memo export (Markdown + HTML)
src/llm.py        OPTIONAL Claude polish (ANTHROPIC_API_KEY) — core needs no key
src/cli.py        terminal interface
server.py         stdlib dashboard (zero installs beyond pandas)
app.py            Streamlit app
tests/            14 offline pytest tests — `pytest tests/`
```

## Screenshots

*Placeholder — capture after deploying:* (1) verdict header + scorecard bars,
(2) Bull vs Bear columns, (3) scenario stress table, (4) downloaded memo.

## Sellable product pack

- [`PITCH.md`](PITCH.md) — 30-second and 2-minute pitches, customers, proposed
  pricing, GTM, objection handling, ready-to-post forum drafts (not posted).
- [`BUSINESS.md`](BUSINESS.md) — unit economics, cost structure, v1→v3 roadmap.

## Honest limitations

- US-listed, EDGAR-filing companies only; fundamentals are annual (10-K)
  granularity — this is a thesis stress-test, not a trading signal.
- Category scores cap at 0–100: for extreme growers (NVDA growth = 100)
  scenario deltas understate sensitivity until the shock bites through the cap.
- Some filers' cash-flow tag variants can leave FCF blank (shown as `n/a`,
  e.g. NVDA in the case study) — blank is honest; the engine never estimates.
- XBRL parsing assumes standard us-gaap tags; exotic filers may return
  partial metrics, which lowers the reported data-completeness score.
- Valuation uses latest-FY EPS — trailing, not forward. No analyst estimates
  (those aren't free), no news sentiment, no insider data in v1 (see roadmap).

## Licence

MIT. Built by Samrat Banerjee as part of a finance-AI product series that
began with [finance-ai-lab](https://github.com/risootooo/finance-ai-lab).
