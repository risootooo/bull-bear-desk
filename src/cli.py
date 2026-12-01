"""CLI — python -m src.cli AAPL [--offline] [--memo-dir DIR]"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.analysis import analyse  # noqa: E402
from src.memo import memo_html, memo_markdown  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="bull-bear-desk", description="BullBear Desk debate engine")
    p.add_argument("symbol")
    p.add_argument("--offline", action="store_true", help="use labelled SAMPLE data")
    p.add_argument("--memo-dir", default=None, help="also write memo .md and .html here")
    p.add_argument("--json", action="store_true", help="print full result as JSON")
    args = p.parse_args(argv)

    a = analyse(args.symbol, offline=args.offline)
    if args.json:
        print(json.dumps(a, indent=2, default=str))
    else:
        m, s = a["metrics"], a["score"]
        print(f"\n=== BullBear Desk — {a['symbol']} ({m.get('company_name','')}) ===")
        print(f"Data: {a['fundamentals_source']} | {a['price_source']}")
        print(f"Close ${m['last_close']} ({m['price_date']}) · Mkt cap ${m['market_cap_bn']}bn · "
              f"P/E {m['pe_ratio']} · Rev growth {m['revenue_growth_yoy_pct']}% · Net margin {m['net_margin_pct']}%")
        print(f"\nVERDICT: {s['verdict']}  (total {s['total']}/100, confidence {s['confidence_pct']}%)")
        for k, v in s["categories"].items():
            print(f"  {k:<14} {v}/100")
        print("\nBULL:"); [print(f"  - {x}") for x in a["debate"]["bull"]]
        print("BEAR:"); [print(f"  - {x}") for x in a["debate"]["bear"]]
        print("RISK:"); [print(f"  - {x}") for x in a["debate"]["risk"]]
        print("\nSCENARIOS:")
        for sc in a["scenarios"]:
            print(f"  {sc['name']:<45} {sc['total']:>5}  {sc['verdict']:<8} Δ {sc['delta_vs_base']:+}")
    if args.memo_dir:
        os.makedirs(args.memo_dir, exist_ok=True)
        with open(os.path.join(args.memo_dir, f"{a['symbol']}-memo.md"), "w") as f:
            f.write(memo_markdown(a))
        with open(os.path.join(args.memo_dir, f"{a['symbol']}-memo.html"), "w") as f:
            f.write(memo_html(a))
        print(f"\nMemo written to {args.memo_dir}/{a['symbol']}-memo.md and .html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
