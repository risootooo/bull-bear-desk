"""Debate engine — Bull, Bear and Risk Officer argue ONLY from computed
metrics. Every argument string embeds the metric value that supports it;
there is no free-text generation in the core engine."""
from __future__ import annotations


def _f(v, suffix=""):
    return f"{v}{suffix}" if v is not None else "n/a"


def bull_case(m: dict, s: dict) -> list[str]:
    pts, c = [], s["categories"]
    if (m.get("revenue_growth_yoy_pct") or -999) > 5:
        pts.append(f"Growth is real, not hoped for: revenue grew {_f(m['revenue_growth_yoy_pct'],'%')} YoY "
                   f"to ${_f(m['revenue_latest_bn'])}bn (EDGAR 10-K), growth score {c['growth']}/100.")
    if (m.get("revenue_cagr_3y_pct") or -999) > 8:
        pts.append(f"It compounds: 3-year revenue CAGR is {_f(m['revenue_cagr_3y_pct'],'%')}.")
    if (m.get("net_margin_pct") or -999) > 15:
        pts.append(f"Profitability is elite: net margin {_f(m['net_margin_pct'],'%')} and "
                   f"operating margin {_f(m['operating_margin_pct'],'%')} — quality score {c['quality']}/100.")
    if (m.get("roe_pct") or -999) > 20:
        pts.append(f"Capital efficiency: ROE of {_f(m['roe_pct'],'%')} on the latest fiscal year.")
    if (m.get("fcf_latest_bn") or -999) > 0:
        pts.append(f"Cash backs the story: free cash flow of ${_f(m['fcf_latest_bn'])}bn "
                   f"({_f(m['fcf_margin_pct'],'%')} FCF margin, {_f(m['fcf_yield_pct'],'%')} FCF yield).")
    if (m.get("return_3m_pct") or -999) > 0:
        pts.append(f"The tape agrees: +{_f(m['return_3m_pct'],'%')} over 3 months, "
                   f"{_f(m['return_12m_pct'],'%')} over 12 months; momentum score {c['momentum']}/100.")
    if m.get("sma50_above_sma200"):
        pts.append("Trend structure is intact: the 50-day average sits above the 200-day average.")
    if (m.get("debt_to_equity") if m.get("debt_to_equity") is not None else 999) < 1:
        pts.append(f"Balance sheet is not a constraint: debt/equity of {_f(m['debt_to_equity'])}.")
    return pts or ["The Bull finds no metric that clears its evidence bar — an honest no-case."]


def bear_case(m: dict, s: dict) -> list[str]:
    pts, c = [], s["categories"]
    if (m.get("pe_ratio") or 0) > 30:
        pts.append(f"You pay up for it: P/E of {_f(m['pe_ratio'])}x and P/S of {_f(m['ps_ratio'])}x leave "
                   f"no room for disappointment — valuation score only {c['valuation']}/100.")
    if (m.get("revenue_growth_yoy_pct") if m.get("revenue_growth_yoy_pct") is not None else 999) < 5:
        pts.append(f"Growth is slowing to {_f(m['revenue_growth_yoy_pct'],'%')} YoY — a growth multiple "
                   "on a maturing revenue line.")
    if (m.get("return_3m_pct") if m.get("return_3m_pct") is not None else 999) < 0:
        pts.append(f"Momentum has rolled over: {_f(m['return_3m_pct'],'%')} over the last 3 months.")
    if m.get("sma50_above_sma200") is False:
        pts.append("Trend is broken: the 50-day average is below the 200-day average.")
    if (m.get("pct_below_52w_high") if m.get("pct_below_52w_high") is not None else 0) <= -15:
        pts.append(f"Price sits {_f(abs(m['pct_below_52w_high']),'%')} below its 52-week high of "
                   f"${_f(m['high_52w'])} — sustained distribution, not a dip.")
    if (m.get("volatility_30d_ann_pct") or 0) >= 35:
        pts.append(f"Risk is being repriced: 30-day annualised volatility is {_f(m['volatility_30d_ann_pct'],'%')}.")
    if (m.get("max_drawdown_pct") if m.get("max_drawdown_pct") is not None else 0) <= -25:
        pts.append(f"This name has already shown it can fall: max drawdown {_f(m['max_drawdown_pct'],'%')} "
                   "in the price history used.")
    if (m.get("debt_to_equity") or 0) > 1.5:
        pts.append(f"Leverage amplifies any miss: debt/equity of {_f(m['debt_to_equity'])} "
                   f"(${_f(m['total_debt_bn'])}bn total debt vs ${_f(m['cash_bn'])}bn cash).")
    return pts or ["The Bear finds no metric that clears its evidence bar — an honest no-case."]


def risk_officer(m: dict, s: dict) -> list[str]:
    pts = []
    pts.append(f"Position-risk summary: total score {s['total']}/100, weakest pillar is "
               f"{s['weakest_category']} at {s['categories'][s['weakest_category']]}/100.")
    if (m.get("volatility_30d_ann_pct") or 0) >= 30:
        pts.append(f"Size for the vol: {_f(m['volatility_30d_ann_pct'],'%')} annualised volatility means "
                   "a 1-day 2-sigma move is roughly "
                   f"{round(m['volatility_30d_ann_pct'] / (252 ** 0.5) * 2, 1)}% — size accordingly.")
    if (m.get("net_debt_bn") or 0) > 0:
        pts.append(f"Net debt is ${_f(m['net_debt_bn'])}bn; in a stress case the equity absorbs "
                   "operating shocks first.")
    else:
        pts.append(f"Net cash position (${_f(m['cash_bn'])}bn cash vs ${_f(m['total_debt_bn'])}bn debt) "
                   "lowers refinancing risk.")
    pts.append(f"Data completeness is {_f(m['data_completeness_pct'],'%')} of tracked metrics — "
               "treat missing fields as unknown risk, not as zero risk.")
    return pts


def build_debate(m: dict, s: dict) -> dict:
    return {"bull": bull_case(m, s), "bear": bear_case(m, s), "risk": risk_officer(m, s)}
