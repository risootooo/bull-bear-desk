"""Offline-safe tests — sample data only, no network."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.analysis import analyse
from src.data import parse_company_facts, sample_fundamentals, sample_price_history
from src.debate import build_debate
from src.memo import memo_html, memo_markdown
from src.metrics import compute_metrics
from src.scenarios import run_scenarios
from src.scoring import score_all, score_growth, score_valuation


def _metrics():
    return compute_metrics(sample_fundamentals("TEST"), sample_price_history("TEST"))


def test_parse_company_facts_extracts_annual():
    facts = {"entityName": "Acme", "facts": {"us-gaap": {
        "Revenues": {"units": {"USD": [
            {"form": "10-K", "fp": "FY", "fy": 2024, "end": "2024-12-31", "val": 200, "filed": "2025-02-01"},
            {"form": "10-K", "fp": "FY", "fy": 2023, "end": "2023-12-31", "val": 100, "filed": "2024-02-01"},
            {"form": "10-Q", "fp": "Q1", "fy": 2025, "end": "2025-03-31", "val": 60, "filed": "2025-05-01"},
        ]}}}}}
    out = parse_company_facts(facts)
    assert out["company_name"] == "Acme"
    assert [r["val"] for r in out["revenue"]] == [100.0, 200.0]  # 10-Q excluded


def test_parse_prefers_most_recent_tag_series():
    # Filer switched tags: preferred tag stops at FY2022, fallback runs newer.
    def u(fy, val):
        return {"form": "10-K", "fp": "FY", "fy": fy, "end": f"{fy}-01-31", "val": val,
                "filed": f"{fy}-03-01", "start": f"{fy-1}-02-01"}
    facts = {"entityName": "SwitchCo", "facts": {"us-gaap": {
        "RevenueFromContractWithCustomerExcludingAssessedTax": {"units": {"USD": [u(2021, 10), u(2022, 20)]}},
        "Revenues": {"units": {"USD": [u(2022, 20), u(2023, 30), u(2024, 45)]}},
    }}}
    out = parse_company_facts(facts)
    assert out["revenue"][-1]["fy"] == 2024 and out["revenue"][-1]["val"] == 45.0


def test_metrics_growth_and_margins():
    m = _metrics()
    assert m["revenue_growth_yoy_pct"] == 12.32  # 138 -> 155 sample series tail
    assert m["net_margin_pct"] == 20.0
    assert m["pe_ratio"] is not None and m["market_cap_bn"] is not None


def test_scoring_rubric_bounds():
    s = score_all(_metrics())
    assert 0 <= s["total"] <= 100
    assert all(0 <= v <= 100 for v in s["categories"].values())
    assert abs(sum(s["weights"].values()) - 1.0) < 1e-9


def test_score_growth_monotonic():
    m = _metrics()
    low = dict(m, revenue_growth_yoy_pct=-10, revenue_cagr_3y_pct=-5, net_income_growth_yoy_pct=-20)
    high = dict(m, revenue_growth_yoy_pct=30, revenue_cagr_3y_pct=25, net_income_growth_yoy_pct=40)
    assert score_growth(high) > score_growth(low)


def test_valuation_prefers_cheap():
    m = _metrics()
    cheap = dict(m, pe_ratio=10, ps_ratio=1.0, fcf_yield_pct=7)
    dear = dict(m, pe_ratio=45, ps_ratio=14, fcf_yield_pct=0.4)
    assert score_valuation(cheap) > score_valuation(dear)


def test_multiple_compression_lowers_valuation_score():
    m = _metrics()
    assert score_valuation(m, multiple_adj=1.33) < score_valuation(m, multiple_adj=1.0)


def test_verdict_thresholds():
    m = _metrics()
    strong = dict(m, revenue_growth_yoy_pct=30, revenue_cagr_3y_pct=25, net_income_growth_yoy_pct=40,
                  net_margin_pct=32, operating_margin_pct=38, roe_pct=40, fcf_margin_pct=28,
                  pe_ratio=11, ps_ratio=1.2, fcf_yield_pct=7, return_3m_pct=25, return_12m_pct=45,
                  pct_below_52w_high=-2, debt_to_equity=0.2, volatility_30d_ann_pct=14,
                  max_drawdown_pct=-9)
    assert score_all(strong)["verdict"] == "BULL"
    weak = dict(m, revenue_growth_yoy_pct=-12, revenue_cagr_3y_pct=-6, net_income_growth_yoy_pct=-25,
                net_margin_pct=-2, operating_margin_pct=-1, roe_pct=-4, fcf_margin_pct=-8,
                pe_ratio=48, ps_ratio=15, fcf_yield_pct=0.2, return_3m_pct=-22, return_12m_pct=-35,
                pct_below_52w_high=-45, debt_to_equity=3.5, volatility_30d_ann_pct=65,
                max_drawdown_pct=-62, sma50_above_sma200=False)
    assert score_all(weak)["verdict"] == "BEAR"


def test_debate_claims_cite_metrics():
    m = _metrics(); s = score_all(m); d = build_debate(m, s)
    joined = " ".join(d["bull"] + d["bear"])
    assert "%" in joined and any(ch.isdigit() for ch in joined)
    assert len(d["risk"]) >= 2


def test_scenarios_move_scores():
    m = _metrics(); base = score_all(m); sc = {x["id"]: x for x in run_scenarios(m, base)}
    assert sc["earnings_miss"]["total"] < base["total"]
    assert sc["bull_case"]["total"] > base["total"]
    assert sc["multiple_compression"]["total"] < base["total"]
    assert sc["hard_landing"]["total"] < sc["earnings_miss"]["total"]


def test_memo_markdown_contents():
    a = analyse("TEST", offline=True)
    md = memo_markdown(a)
    for needle in ["Investment Committee Memo", "Bull case", "Bear case",
                   "Scenario stress", "not financial advice", a["score"]["verdict"]]:
        assert needle in md


def test_memo_html_contents():
    a = analyse("TEST", offline=True)
    h = memo_html(a)
    assert h.startswith("<!DOCTYPE html>") and a["symbol"] in h


def test_offline_analysis_shape():
    a = analyse("TEST", offline=True)
    assert a["fundamentals_source"].startswith("SAMPLE")
    assert len(a["scenarios"]) == 4
    assert set(a["score"]["categories"]) == {"growth", "quality", "valuation", "momentum", "balance_sheet"}


def test_missing_data_scores_neutral_not_crash():
    m = {k: None for k in ["revenue_growth_yoy_pct", "revenue_cagr_3y_pct", "net_income_growth_yoy_pct",
                           "net_margin_pct", "operating_margin_pct", "roe_pct", "fcf_margin_pct",
                           "pe_ratio", "ps_ratio", "fcf_yield_pct", "return_3m_pct", "return_12m_pct",
                           "sma50_above_sma200", "pct_below_52w_high", "debt_to_equity",
                           "net_debt_bn", "fcf_latest_bn", "volatility_30d_ann_pct", "max_drawdown_pct"]}
    s = score_all(m)
    assert s["total"] == 50.0 and s["verdict"] == "NEUTRAL"
