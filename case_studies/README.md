# Case studies — generated 2026-12-01

Both memos were produced by `python -m src.cli <TICKER> --memo-dir case_studies`
against **live** data on 2026-12-01: fundamentals from SEC EDGAR XBRL
companyfacts, prices from the Yahoo chart API (last close 2026-11-30).

- **AAPL** — Verdict BULL 63.6/100 (confidence 56%). Revenue $478.83bn
  (+15.06% YoY), net margin 27.6%, FCF $136.06bn, P/E 39.4×. Earnings-miss
  stress flips the verdict to NEUTRAL (55.8).
- **NVDA** — Verdict BULL 62.1/100 (confidence 53%). Revenue $215.94bn
  (+65.47% YoY), net margin 55.6%, P/E 31.1×, but momentum 15.9/100
  (−30.9% over 3 months, price 36.24% below its 52-week high). Rate-shock
  stress flips the verdict to NEUTRAL (59.2). FCF shows `n/a`: NVDA's
  cash-flow tag variants left the FCF inputs incomplete, and the engine
  reports blank rather than estimating — see README limitations.

Reproduce: clone the repo, `python -m src.cli AAPL --memo-dir out`.
Numbers will move as filings and prices update; that is the point.
