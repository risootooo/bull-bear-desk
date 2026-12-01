"""Scenario stress — what-if shocks that recompute the judge's score.

Each scenario returns a shocked copy of the metrics (fundamental scenarios)
or a valuation adjustment (multiple scenario), re-scores it, and reports
the delta vs the base case so the user sees how the verdict moves.
"""
from __future__ import annotations

import copy

from .scoring import score_all

SCENARIOS = [
    {"id": "earnings_miss", "name": "Earnings miss — growth shock",
     "description": "Revenue growth cut by 20pp and net-income growth cut by 20pp (a bad year)."},
    {"id": "multiple_compression", "name": "Rate shock — multiple compression",
     "description": "Fair P/E and P/S compress 25% (higher rates); market multiples are judged against the compressed bar (adj x1.33)."},
    {"id": "bull_case", "name": "Bull case — growth acceleration",
     "description": "Revenue growth +10pp, net margin +3pp, momentum +10pp (execution delivers)."},
    {"id": "hard_landing", "name": "Hard landing — combined stress",
     "description": "Growth -20pp, net margin -5pp, 3-month momentum -15pp, fair multiple compresses 25%."},
]


def _shock(m: dict, rev_growth_pp=0.0, ni_growth_pp=0.0, net_margin_pp=0.0, ret3m_pp=0.0):
    x = copy.deepcopy(m)
    if x.get("revenue_growth_yoy_pct") is not None:
        x["revenue_growth_yoy_pct"] = round(x["revenue_growth_yoy_pct"] + rev_growth_pp, 2)
    if x.get("net_income_growth_yoy_pct") is not None:
        x["net_income_growth_yoy_pct"] = round(x["net_income_growth_yoy_pct"] + ni_growth_pp, 2)
    if x.get("net_margin_pct") is not None:
        x["net_margin_pct"] = round(x["net_margin_pct"] + net_margin_pp, 2)
    if x.get("return_3m_pct") is not None:
        x["return_3m_pct"] = round(x["return_3m_pct"] + ret3m_pp, 2)
    return x


def run_scenarios(m: dict, base_score: dict) -> list[dict]:
    out = []
    shocks = {
        "earnings_miss": (_shock(m, rev_growth_pp=-20, ni_growth_pp=-20), 1.0),
        "multiple_compression": (m, 1 / 0.75),
        "bull_case": (_shock(m, rev_growth_pp=10, net_margin_pp=3, ret3m_pp=10), 1.0),
        "hard_landing": (_shock(m, rev_growth_pp=-20, net_margin_pp=-5, ret3m_pp=-15), 1 / 0.75),
    }
    for sc in SCENARIOS:
        shocked, adj = shocks[sc["id"]]
        s = score_all(shocked, multiple_adj=adj)
        out.append({**sc, "total": s["total"], "verdict": s["verdict"],
                    "categories": s["categories"],
                    "delta_vs_base": round(s["total"] - base_score["total"], 1),
                    "verdict_changed": s["verdict"] != base_score["verdict"]})
    return out
