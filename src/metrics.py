"""Metric computation — every number the debate cites comes from here."""
from __future__ import annotations

import pandas as pd


def _last(series: list, n: int = 1):
    return series[-n]["val"] if series and len(series) >= n else None


def _pct(a, b):
    return round(float(a / b - 1) * 100, 2) if a is not None and b not in (None, 0) else None


def compute_metrics(fund: dict, df: pd.DataFrame, price_source: str = "") -> dict:
    rev, ni, oi = fund.get("revenue", []), fund.get("net_income", []), fund.get("operating_income", [])
    ocf, capex = fund.get("operating_cash_flow", []), fund.get("capex", [])
    cash, debt, sdebt = fund.get("cash", []), fund.get("debt", []), fund.get("short_debt", [])
    eq, sh, eps = fund.get("equity", []), fund.get("shares", []), fund.get("eps_diluted", [])

    m: dict = {"company_name": fund.get("company_name", ""), "price_source": price_source}
    m["fiscal_years"] = [r["fy"] for r in rev]
    m["revenue_latest_bn"] = round(_last(rev) / 1e9, 2) if _last(rev) else None
    m["revenue_growth_yoy_pct"] = _pct(_last(rev), _last(rev, 2))
    if len(rev) >= 4:
        yrs = rev[-1]["fy"] - rev[-4]["fy"]
        m["revenue_cagr_3y_pct"] = round(((rev[-1]["val"] / rev[-4]["val"]) ** (1 / yrs) - 1) * 100, 2) if yrs else None
    else:
        m["revenue_cagr_3y_pct"] = None
    m["net_margin_pct"] = round(_last(ni) / _last(rev) * 100, 2) if _last(ni) and _last(rev) else None
    m["operating_margin_pct"] = round(_last(oi) / _last(rev) * 100, 2) if _last(oi) and _last(rev) else None
    fcf = (_last(ocf) - _last(capex)) if _last(ocf) is not None and _last(capex) is not None else None
    m["fcf_latest_bn"] = round(fcf / 1e9, 2) if fcf is not None else None
    m["fcf_margin_pct"] = round(fcf / _last(rev) * 100, 2) if fcf is not None and _last(rev) else None
    m["roe_pct"] = round(_last(ni) / _last(eq) * 100, 2) if _last(ni) and _last(eq) else None
    total_debt = (_last(debt) or 0) + (_last(sdebt) or 0) if _last(debt) is not None or _last(sdebt) is not None else None
    m["total_debt_bn"] = round(total_debt / 1e9, 2) if total_debt is not None else None
    m["debt_to_equity"] = round(total_debt / _last(eq), 2) if total_debt is not None and _last(eq) else None
    m["cash_bn"] = round(_last(cash) / 1e9, 2) if _last(cash) else None
    m["net_debt_bn"] = round((total_debt - (_last(cash) or 0)) / 1e9, 2) if total_debt is not None else None
    m["eps_diluted"] = round(_last(eps), 2) if _last(eps) else None
    m["shares_bn"] = round(_last(sh) / 1e9, 3) if _last(sh) else None
    m["net_income_growth_yoy_pct"] = _pct(_last(ni), _last(ni, 2))

    # ---- price metrics
    close = df["close"].astype(float)
    last = float(close.iloc[-1])
    def ret(n):
        return round(float(last / close.iloc[-n - 1] - 1) * 100, 2) if len(close) > n else None
    daily = close.pct_change().dropna()
    high52, low52 = float(close.tail(252).max()), float(close.tail(252).min())
    m.update({
        "last_close": round(last, 2), "price_date": str(pd.Timestamp(df["date"].iloc[-1]).date()),
        "return_1m_pct": ret(21), "return_3m_pct": ret(63),
        "return_6m_pct": ret(126), "return_12m_pct": ret(252),
        "volatility_30d_ann_pct": round(float(daily.tail(30).std()) * (252 ** 0.5) * 100, 2),
        "max_drawdown_pct": round(float((close / close.cummax() - 1).min()) * 100, 2),
        "high_52w": round(high52, 2), "low_52w": round(low52, 2),
        "pct_below_52w_high": round(float(last / high52 - 1) * 100, 2),
        "range_position_pct": round(float((last - low52) / (high52 - low52)) * 100, 1) if high52 > low52 else None,
        "sma50_above_sma200": bool(close.tail(50).mean() > close.tail(200).mean()) if len(close) >= 200 else None,
    })
    # ---- valuation (price x EDGAR shares / fundamentals)
    if _last(sh):
        mcap = last * _last(sh)
        m["market_cap_bn"] = round(mcap / 1e9, 1)
        m["pe_ratio"] = round(last / _last(eps), 1) if _last(eps) else None
        m["ps_ratio"] = round(mcap / _last(rev), 2) if _last(rev) else None
        bvps = _last(eq) / _last(sh) if _last(eq) else None
        m["pb_ratio"] = round(last / bvps, 2) if bvps else None
        m["fcf_yield_pct"] = round(fcf / mcap * 100, 2) if fcf is not None else None
    else:
        m.update({"market_cap_bn": None, "pe_ratio": None, "ps_ratio": None, "pb_ratio": None, "fcf_yield_pct": None})
    m["data_completeness_pct"] = round(
        sum(1 for v in m.values() if v is not None) / max(1, len(m)) * 100, 0)
    return m
