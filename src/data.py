"""Live free data layer — no API keys.

Sources:
  * SEC EDGAR XBRL companyfacts (https://data.sec.gov/api/xbrl/companyfacts/)
    — one call returns the full XBRL history. We extract annual (10-K, FY)
    series for revenue, net income, operating income, operating cash flow,
    capex, cash, debt, equity, shares outstanding and diluted EPS, then
    compute 5-year trends, margins, growth, leverage and ROE.
  * Yahoo chart API via stdlib urllib — ~2 years of daily prices for
    momentum (1/3/6/12m), volatility, max drawdown and 52-week range.

Every result carries a source label. Offline / unreachable -> a clearly
labelled SAMPLE dataset is returned. Numbers are never fabricated and
never presented as live when they are not.
"""
from __future__ import annotations

import json
import math
import urllib.parse
import urllib.request
from datetime import datetime, timezone

import pandas as pd

USER_AGENT = "bull-bear-desk/1.0 (Samrat Banerjee; research project)"
EDGAR_HEADERS = {"User-Agent": USER_AGENT, "Accept": "application/json"}
_TIMEOUT = 25

KNOWN_CIK = {
    "AAPL": (320193, "Apple Inc."), "MSFT": (789019, "MICROSOFT CORP"),
    "NVDA": (1045810, "NVIDIA CORP"), "AMZN": (1018724, "AMAZON COM INC"),
    "GOOGL": (1652044, "Alphabet Inc."), "META": (1326801, "Meta Platforms, Inc."),
    "TSLA": (1318605, "Tesla, Inc."), "JPM": (19617, "JPMORGAN CHASE & CO"),
    "XOM": (34088, "EXXON MOBIL CORP"), "WMT": (104169, "WALMART INC."),
}

# XBRL tag candidates, in preference order
TAGS = {
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet", "SalesRevenueGoodsNet"],
    "net_income": ["NetIncomeLoss"],
    "operating_income": ["OperatingIncomeLoss"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
    "debt": ["LongTermDebtNoncurrent", "LongTermDebt", "DebtLongtermAndShorttermCombinedAmount"],
    "short_debt": ["LongTermDebtCurrent", "DebtCurrent"],
    "equity": ["StockholdersEquity"],
    "shares": ["WeightedAverageNumberOfDilutedSharesOutstanding"],
    "eps_diluted": ["EarningsPerShareDiluted"],
}


def _get(url: str, headers: dict | None = None) -> bytes:
    req = urllib.request.Request(url, headers=headers or {"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:  # noqa: S310 fixed hosts
        return resp.read()


def ticker_to_cik(ticker: str) -> tuple[int | None, str]:
    t = ticker.upper()
    try:
        raw = json.loads(_get("https://www.sec.gov/files/company_tickers.json", EDGAR_HEADERS))
        for row in raw.values():
            if row["ticker"].upper() == t:
                return int(row["cik_str"]), row["title"]
    except Exception:
        pass
    if t in KNOWN_CIK:
        cik, title = KNOWN_CIK[t]
        return cik, title + " (offline lookup)"
    return None, ""


def _annual_series(facts: dict, tag_candidates: list[str]) -> list[dict]:
    """Latest value per fiscal year from 10-K FY frames, sorted by year."""
    gaap = facts.get("facts", {}).get("us-gaap", {})
    for tag in tag_candidates:
        if tag not in gaap:
            continue
        units = gaap[tag].get("units", {})
        series = units.get("USD") or units.get("USD/shares") or units.get("shares") or []
        annual = {}
        for u in series:
            # Flow items filed in a 10-K can include Q4-only durations tagged
            # fp=FY — require a full-year duration (~300-400 days) when a
            # start date exists, or margins/growth come out wildly wrong.
            if u.get("start") and u.get("end"):
                try:
                    dur = (pd.Timestamp(u["end"]) - pd.Timestamp(u["start"])).days
                    if not (300 <= dur <= 400):
                        continue
                except Exception:
                    continue
            if u.get("form") == "10-K" and u.get("fp") == "FY" and u.get("fy"):
                # keep the value with the latest filed date for that FY
                prev = annual.get(u["fy"])
                if prev is None or u.get("filed", "") >= prev.get("filed", ""):
                    annual[u["fy"]] = u
        if len(annual) >= 2:
            return [annual[y] for y in sorted(annual)][-6:]
    return []


def _best_series(facts: dict, candidates: list[str]) -> list[dict]:
    """Pick the candidate tag whose series reaches the most recent fiscal
    year — filers switch tags over time (e.g. NVDA's preferred revenue tag
    ends in FY2022 while 'Revenues' runs to FY2026); picking the first tag
    with any data silently mixes eras and wrecks margins."""
    best: list[dict] = []
    for tag in candidates:
        rows = _annual_series(facts, [tag])
        if rows and (not best or rows[-1]["fy"] > best[-1]["fy"]
                     or (rows[-1]["fy"] == best[-1]["fy"] and len(rows) > len(best))):
            best = rows
    return best


def parse_company_facts(facts: dict) -> dict:
    """Pure parser (testable offline): companyfacts JSON -> annual fundamentals."""
    out: dict[str, list] = {}
    for key, candidates in TAGS.items():
        rows = _best_series(facts, candidates)
        out[key] = [{"fy": r["fy"], "end": r.get("end"), "val": float(r["val"])} for r in rows]
    out["company_name"] = facts.get("entityName", "")
    return out


def get_fundamentals(ticker: str) -> tuple[dict, str]:
    cik, _ = ticker_to_cik(ticker)
    if cik is None:
        return sample_fundamentals(ticker), "SAMPLE (offline fallback — unknown ticker)"
    try:
        raw = json.loads(_get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", EDGAR_HEADERS))
        parsed = parse_company_facts(raw)
        if len(parsed.get("revenue", [])) >= 2:
            return parsed, "LIVE — SEC EDGAR XBRL companyfacts"
    except Exception:
        pass
    return sample_fundamentals(ticker), "SAMPLE (offline fallback — EDGAR unreachable)"


# ------------------------------------------------------------------ prices
def sample_price_history(symbol: str, days: int = 500) -> pd.DataFrame:
    import random
    import zlib
    # crc32, not hash(): Python's str hash is randomised per process,
    # which would make the "deterministic" sample differ on every run.
    rng = random.Random(zlib.crc32(symbol.upper().encode()))
    price, rows = 100.0, []
    dates = pd.bdate_range("2024-01-02", periods=days)
    for i, d in enumerate(dates):
        drift = 0.0005 + 0.0008 * math.sin(i / 23.0)
        price *= math.exp(drift + rng.gauss(0, 0.015))
        rows.append({"date": d, "open": price * 0.998, "high": price * 1.008,
                     "low": price * 0.992, "close": price,
                     "volume": int(1_000_000 * (1 + abs(rng.gauss(0, 0.4))))})
    return pd.DataFrame(rows)


def get_price_history(symbol: str) -> tuple[pd.DataFrame, str]:
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/"
           f"{urllib.parse.quote(symbol.upper())}?range=2y&interval=1d")
    try:
        raw = json.loads(_get(url, {"User-Agent": "Mozilla/5.0 bull-bear-desk"}))
        result = raw["chart"]["result"][0]
        q = result["indicators"]["quote"][0]
        df = pd.DataFrame({
            "date": pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_localize(None),
            "open": q["open"], "high": q["high"], "low": q["low"],
            "close": q["close"], "volume": q["volume"],
        }).dropna(subset=["close"]).reset_index(drop=True)
        if len(df) >= 60:
            return df, "LIVE — Yahoo chart API"
    except Exception:
        pass
    return sample_price_history(symbol), "SAMPLE (offline fallback — not live data)"


# ------------------------------------------------------------------ sample
def sample_fundamentals(ticker: str) -> dict:
    """Deterministic labelled SAMPLE fundamentals (never presented as live)."""
    rev = [100.0, 112.0, 121.0, 138.0, 155.0]
    ni = [18.0, 21.0, 22.0, 27.0, 31.0]
    yrs = [2021, 2022, 2023, 2024, 2025]
    def s(vals, scale=1e9):
        return [{"fy": y, "end": f"{y}-09-30", "val": v * scale} for y, v in zip(yrs, vals)]
    return {
        "company_name": f"{ticker.upper()} (SAMPLE COMPANY)",
        "revenue": s(rev), "net_income": s(ni), "operating_income": s([24.0, 28.0, 30.0, 36.0, 41.0]),
        "operating_cash_flow": s([26.0, 30.0, 33.0, 40.0, 45.0]),
        "capex": s([4.0, 4.5, 5.0, 5.5, 6.0]),
        "cash": s([20.0, 22.0, 25.0, 28.0, 30.0]),
        "debt": s([50.0, 48.0, 45.0, 42.0, 40.0]), "short_debt": s([5.0] * 5),
        "equity": s([60.0, 65.0, 70.0, 78.0, 85.0]),
        "shares": s([5.0, 4.9, 4.8, 4.7, 4.6]), "eps_diluted": s([3.6, 4.3, 4.6, 5.7, 6.7], scale=1.0),
    }


def retrieved_stamp() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
