# BullBear Desk — Pitch Pack

*All pricing below is proposed pricing for validation, not claimed sales.
Nothing in this pack has been posted publicly; the forum drafts at the end
are drafts for the founder to approve and post himself.*

## 30-second elevator pitch

"Every retail investor has had this moment: a stock is hyped everywhere,
you're about to act, and there's no structured way to ask 'what's the case
*against* this?' BullBear Desk is an investment-committee in a box. Give it
any US ticker and in minutes it pulls the company's real SEC filings and
live prices, stages a Bull-versus-Bear debate where every argument cites a
real metric, stress-tests the thesis under an earnings miss and a rate
shock, and hands you a scored verdict and a committee memo you can share.
It's the discipline of a research desk, at the speed of a search box."

## 2-minute pitch script

**[Problem — 30s]** "Retail participation is at record levels, but the
tooling is split in two: hype on one side — social feeds, tip channels,
fluent chatbot answers with invented numbers — and professional research
on the other side, paywalled and written for institutions. The individual
investor, the MBA student, the small newsletter writer: they make
five-figure decisions with less process than a student investment club."

**[Solution — 40s]** "BullBear Desk gives them the club's process as
software. One ticker in — five things out. One, real fundamentals: five
years of revenue, margins, cash flow and leverage straight from SEC EDGAR.
Two, a debate: a Bull, a Bear and a Risk Officer who are only allowed to
argue from computed metrics — every claim carries its number. Three, a
judge: a transparent, published scoring rubric across growth, quality,
valuation, momentum and balance-sheet risk. Four, stress tests: an
earnings miss, a multiple compression, a hard landing — and you watch the
verdict move. Five, a memo: an investment-committee document you can
export, share and defend. Live demo: AAPL scores BULL at 63.6 — and an
earnings miss flips it to NEUTRAL. NVDA scores BULL on fundamentals with
growth at 100 — while its momentum pillar flashes 15.9. That tension is
exactly what an investor needs to see *before* acting."

**[Why us / moat — 25s]** "Chatbots hallucinate numbers; screeners give
you ratios with no argument. Our wedge is *structured, reproducible,
cited* judgement: same inputs, same verdict, every figure traceable to a
filing. The rubric is open — users can audit it, fork it, tune the
weights to their own house view. Trust is the product."

**[Business — 25s]** "Our data costs are near zero — EDGAR and public
price feeds are free — so margins survive at consumer price points. Free
demo for reach, Pro at $19–49 a month for investors and newsletter
writers who run this weekly, Team at $149–299 for clubs and boutiques
who need shared memos and watchlists. We're starting where the pain is
loudest: investor communities, campus finance clubs and independent
newsletter writers — people who already publish theses and need them
stress-tested in public."

## Problem / solution summary

| | |
|---|---|
| **Problem** | Investment decisions made on hype or on fluent, unsourced AI answers; professional committee process is paywalled and slow. |
| **Solution** | Deterministic debate engine over real filings + live prices: metric-cited Bull/Bear/Risk arguments, published scoring rubric, scenario stress, exportable memo. |
| **Proof** | Working product; live case studies (AAPL, NVDA) generated from real EDGAR/Yahoo data on 2026-12-01, in the repo. |

## Target customers

1. **Retail investor communities** (Discord/Telegram/Reddit groups) —
   moderators and active members who want a shared, neutral stress-test
   before the group piles into a name.
2. **Independent finance newsletter writers** — a weekly debate memo is
   content: sourced, visual, and different from every other Substack.
3. **MBA / finance clubs and student investment funds** — a teaching-grade
   committee process; every number traceable to a filing for classroom
   discussion.
4. **Small research boutiques / RIA one-person desks** — first-draft
   committee memos in minutes instead of an analyst-day.

## Proposed pricing (to validate)

| Tier | Price | Includes | Reasoning |
|---|---|---|---|
| Demo | Free | 3 tickers/day, web dashboard, watermarked memo | Reach + Product Hunt / community virality; data costs are ~zero so free is survivable. |
| Pro | $19–49/mo | Unlimited tickers, memo export, scenario pack, watchlist re-scores | Anchored under one Bloomberg-terminal *hour*; newsletter writers expense this against subscription revenue. Range leaves room to test $19 vs $49 willingness-to-pay. |
| Team | $149–299/mo | Shared workspaces, club branding on memos, bulk watchlist runs, priority tickers | One student fund or boutique pays this from a single budget line; priced against one analyst-hour per month. |

## Competitor contrast

| | Generic ChatGPT answer | Stock screener | BullBear Desk |
|---|---|---|---|
| Numbers sourced from filings | Often invented | Yes, but raw ratios | Yes — every claim cites its metric |
| Structured for/against debate | Fluent but unstructured | No | Yes — Bull, Bear, Risk Officer |
| Reproducible verdict | No (varies per run) | N/A | Yes — published deterministic rubric |
| Scenario stress | Hand-wavy | No | Yes — verdict recomputed under shocks |
| Shareable committee memo | Copy-paste text | No | Markdown + HTML export |
| Cost to run | API fees | Data licences | Free public data |

## GTM channels

- **Product Hunt** launch with the live AAPL/NVDA case studies as the demo.
- **Reddit** — r/SecurityAnalysis, r/investing, r/stocks: post a real
  debate memo on a heavily-discussed ticker, invite the sub to attack the
  rubric (draft below).
- **LinkedIn** — founder posts the NVDA "growth 100 vs momentum 15.9"
  tension as a native analysis post (draft below).
- **Finance Discords / Telegram communities** — offer moderators a free
  Team workspace for their weekly ticker thread.
- **Campus finance clubs** — free Team tier for one semester in exchange
  for feedback and a demo-day slot.
- **Newsletter cross-promotion** — free Pro for writers who publish one
  BullBear memo a month with attribution.

## Demo-day Q&A / objection handling

- **"Isn't this financial advice?"** — No, and the product says so on
  every output. It is research *tooling*: it structures public data and
  shows its working. Users make their own decisions.
- **"Why not just ask ChatGPT?"** — Ask it twice and compare the numbers.
  Ours are pulled from the filing at runtime, cited inline, and scored by
  a rubric you can read. Fluency isn't evidence.
- **"Your data is free — where's the moat?"** — The moat is the rubric,
  the debate format, the memo workflow and the community trust built on
  reproducibility. Data being free is why our margins work at $19.
- **"Annual fundamentals are stale."** — Correct, and disclosed. v1 is a
  thesis stress-test, not a trading signal. Quarterly (10-Q) granularity
  is first on the roadmap.
- **"What if EDGAR/Yahoo change their APIs?"** — The data layer is one
  module with labelled fallbacks; adding a second price source is a
  contained change, and the scoring/debate core is source-agnostic.
- **"NVDA's FCF was blank in your own case study."** — Yes — its
  cash-flow tag variants left the input incomplete, so the engine printed
  `n/a` instead of estimating. That behaviour *is* the pitch: the tool
  would rather show a gap than invent a number.

## Forum post drafts (DO NOT POST automatically — founder approves)

### Reddit — r/SecurityAnalysis draft

> **Title:** I built an "investment committee" that debates any ticker from its actual SEC filings — here's NVDA, scored
>
> I kept making the same mistake: reading only the bull case on stocks I
> already liked. So I built a tool that forces the other side. It pulls
> 5 years of fundamentals from SEC EDGAR + live prices, then stages a
> Bull / Bear / Risk-Officer debate where every argument has to cite a
> computed metric, scores the stock on a published rubric (growth,
> quality, valuation, momentum, balance-sheet), and stress-tests the
> verdict.
>
> NVDA today: **BULL 62.1/100** — growth 100/100 (revenue +65.5% YoY to
> $215.9bn, net margin 55.6%) but momentum 15.9/100 (−30.9% in 3 months,
> 36% below the 52-week high) and valuation 17.7/100. A rate-shock
> scenario flips the verdict to NEUTRAL.
>
> The rubric is open in the repo — I'd genuinely like this sub to tear
> into the weights. What would you change? [repo link]
>
> *Not financial advice; it's a research tool. FCF is blank for NVDA —
> its cash-flow tags didn't parse cleanly, and the tool prints n/a
> rather than guessing.*

### LinkedIn draft

> Every investor needs a bear in the room.
>
> I built BullBear Desk: give it a ticker, it reads the company's actual
> SEC filings, stages a Bull vs Bear debate where every claim cites a
> real metric, scores the thesis on a transparent rubric, and
> stress-tests the verdict.
>
> This week it scored NVDA a BULL at 62/100 — with growth at a perfect
> 100 (revenue +65% YoY) and momentum at 16 (−31% in three months).
> Both things are true. Seeing them side by side, scored, is the whole
> point.
>
> Live case studies (AAPL + NVDA) and the full rubric are open in the
> repo — link in comments. Built for investor communities, newsletter
> writers and finance clubs. Feedback on the rubric weights very welcome.
>
> #Investing #FinTech #EquityResearch
