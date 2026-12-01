"""Transparent scoring rubric — 5 weighted categories, each 0-100.

Weights: Growth 25%, Quality/Profitability 25%, Valuation 20%,
Momentum 15%, Balance-sheet risk 15%. Every sub-score is a published,
monotonic mapping from a computed metric (see thresholds below) so any
user can reproduce the judge's verdict by hand. Verdict: total >= 60
Bull, <= 40 Bear, otherwise Neutral. Confidence rises with the distance
from 50 and with data completeness.
"""
from __future__ import annotations

WEIGHTS = {"growth": 0.25, "quality": 0.25, "valuation": 0.20, "momentum": 0.15, "balance_sheet": 0.15}


def _clamp(x, lo=0.0, hi=100.0):
    return max(lo, min(hi, x))


def _lin(value, bad, good):
    """Map value linearly: at/below `bad` -> 0-20 zone, at/above `good` -> 80-100 zone."""
    if value is None:
        return 50.0  # neutral when data is missing — never invented
    if good == bad:
        return 50.0
    return _clamp(50 + (value - (bad + good) / 2) / ((good - bad) / 2) * 40)


def score_growth(m: dict) -> float:
    parts = []
    if m.get("revenue_growth_yoy_pct") is not None:
        parts.append(_lin(m["revenue_growth_yoy_pct"], -5, 25))
    if m.get("revenue_cagr_3y_pct") is not None:
        parts.append(_lin(m["revenue_cagr_3y_pct"], 0, 20))
    if m.get("net_income_growth_yoy_pct") is not None:
        parts.append(_lin(m["net_income_growth_yoy_pct"], -10, 30))
    return round(sum(parts) / len(parts), 1) if parts else 50.0


def score_quality(m: dict) -> float:
    parts = []
    if m.get("net_margin_pct") is not None:
        parts.append(_lin(m["net_margin_pct"], 0, 30))
    if m.get("operating_margin_pct") is not None:
        parts.append(_lin(m["operating_margin_pct"], 0, 35))
    if m.get("roe_pct") is not None:
        parts.append(_lin(m["roe_pct"], 0, 30))
    if m.get("fcf_margin_pct") is not None:
        parts.append(_lin(m["fcf_margin_pct"], -5, 25))
    return round(sum(parts) / len(parts), 1) if parts else 50.0


def score_valuation(m: dict, multiple_adj: float = 1.0) -> float:
    """multiple_adj > 1 simulates a compressed fair multiple (rate shock):
    the market multiple is judged against a lower fair bar."""
    parts = []
    if m.get("pe_ratio") is not None:
        parts.append(_lin(m["pe_ratio"] * multiple_adj, 40, 12))  # lower P/E scores higher
    if m.get("ps_ratio") is not None:
        parts.append(_lin(m["ps_ratio"] * multiple_adj, 12, 1.5))
    if m.get("fcf_yield_pct") is not None:
        parts.append(_lin(m["fcf_yield_pct"] / multiple_adj, 0.5, 6))
    return round(sum(parts) / len(parts), 1) if parts else 50.0


def score_momentum(m: dict) -> float:
    parts = []
    if m.get("return_3m_pct") is not None:
        parts.append(_lin(m["return_3m_pct"], -15, 20))
    if m.get("return_12m_pct") is not None:
        parts.append(_lin(m["return_12m_pct"], -20, 40))
    if m.get("sma50_above_sma200") is not None:
        parts.append(70.0 if m["sma50_above_sma200"] else 30.0)
    if m.get("pct_below_52w_high") is not None:
        parts.append(_lin(m["pct_below_52w_high"], -40, 0))
    return round(sum(parts) / len(parts), 1) if parts else 50.0


def score_balance_sheet(m: dict) -> float:
    parts = []
    if m.get("debt_to_equity") is not None:
        parts.append(_lin(m["debt_to_equity"], 3.0, 0.2))
    if m.get("net_debt_bn") is not None and m.get("fcf_latest_bn"):
        nd_fcf = m["net_debt_bn"] / m["fcf_latest_bn"] if m["fcf_latest_bn"] else None
        if nd_fcf is not None:
            parts.append(_lin(nd_fcf, 6, -1))
    if m.get("volatility_30d_ann_pct") is not None:
        parts.append(_lin(m["volatility_30d_ann_pct"], 60, 15))
    if m.get("max_drawdown_pct") is not None:
        parts.append(_lin(m["max_drawdown_pct"], -60, -10))
    return round(sum(parts) / len(parts), 1) if parts else 50.0


def score_all(m: dict, multiple_adj: float = 1.0) -> dict:
    cats = {
        "growth": score_growth(m), "quality": score_quality(m),
        "valuation": score_valuation(m, multiple_adj), "momentum": score_momentum(m),
        "balance_sheet": score_balance_sheet(m),
    }
    total = round(sum(cats[k] * WEIGHTS[k] for k in WEIGHTS), 1)
    verdict = "BULL" if total >= 60 else ("BEAR" if total <= 40 else "NEUTRAL")
    dist = abs(total - 50) / 50  # 0..1
    completeness = (m.get("data_completeness_pct") or 50) / 100
    confidence = round(_clamp(20 + dist * 60 + completeness * 20, 5, 95), 0)
    weakest = min(cats, key=cats.get)
    strongest = max(cats, key=cats.get)
    change_conditions = []
    if verdict != "BULL":
        change_conditions.append(
            f"Verdict flips to BULL if the weakest category ({weakest}, {cats[weakest]}/100) "
            f"improves enough to lift the weighted total from {total} to 60+.")
    if verdict != "BEAR":
        change_conditions.append(
            f"Verdict flips to BEAR if deterioration in {weakest} ({cats[weakest]}/100) "
            f"drags the weighted total from {total} to 40 or below.")
    change_conditions.append(
        f"Strongest pillar today is {strongest} ({cats[strongest]}/100); a reversal there "
        "is the fastest single route to a different verdict.")
    return {"categories": cats, "weights": WEIGHTS, "total": total, "verdict": verdict,
            "confidence_pct": confidence, "weakest_category": weakest,
            "strongest_category": strongest, "what_would_change": change_conditions}
