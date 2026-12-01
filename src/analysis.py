"""Orchestrator — ticker in, full committee pack out."""
from __future__ import annotations

from datetime import date

from .data import get_fundamentals, get_price_history, retrieved_stamp
from .debate import build_debate
from .metrics import compute_metrics
from .scenarios import run_scenarios
from .scoring import score_all


def analyse(symbol: str, offline: bool = False) -> dict:
    symbol = symbol.upper()
    if offline:
        from .data import sample_fundamentals, sample_price_history
        fund, fsrc = sample_fundamentals(symbol), "SAMPLE (forced offline)"
        df, psrc = sample_price_history(symbol), "SAMPLE (forced offline)"
    else:
        fund, fsrc = get_fundamentals(symbol)
        df, psrc = get_price_history(symbol)
    m = compute_metrics(fund, df, psrc)
    s = score_all(m)
    return {
        "symbol": symbol, "generated_date": str(date.today()), "retrieved_utc": retrieved_stamp(),
        "fundamentals_source": fsrc, "price_source": psrc,
        "metrics": m, "score": s, "debate": build_debate(m, s),
        "scenarios": run_scenarios(m, s),
    }
