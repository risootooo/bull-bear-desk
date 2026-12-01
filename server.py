"""BullBear Desk dashboard — stdlib http.server, zero installs beyond pandas.

Run:  PORT=8765 python3 server.py   then open http://localhost:8765/?symbol=AAPL
"""
import html
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from src.analysis import analyse  # noqa: E402

CACHE: dict[str, dict] = {}


def render(symbol: str) -> str:
    if symbol not in CACHE:
        CACHE[symbol] = analyse(symbol)
    a = CACHE[symbol]
    m, s = a["metrics"], a["score"]
    def li(items):
        return "".join(f"<li>{html.escape(x)}</li>" for x in items)
    def bars():
        out = ""
        for k, v in s["categories"].items():
            out += (f"<div class='row'><span>{html.escape(k)}</span>"
                    f"<div class='bar'><div style='width:{v}%'></div></div><b>{v}</b></div>")
        return out
    scen = "".join(
        f"<tr><td>{html.escape(sc['name'])}</td><td>{sc['total']}</td>"
        f"<td>{sc['verdict']}</td><td>{sc['delta_vs_base']:+}</td></tr>" for sc in a["scenarios"])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<title>BullBear Desk — {html.escape(symbol)}</title>
<style>body{{font-family:system-ui;max-width:900px;margin:32px auto;padding:0 18px;color:#17202a}}
.verdict{{font-size:28px;font-weight:700}} .row{{display:flex;gap:10px;align-items:center;margin:5px 0}}
.row span{{width:140px}} .bar{{flex:1;background:#e5e8eb;height:16px;border-radius:4px}}
.bar div{{background:#2e6f4e;height:16px;border-radius:4px}} table{{border-collapse:collapse}}
td,th{{border:1px solid #ccc;padding:5px 10px}} .src{{color:#666;font-size:13px}}</style></head><body>
<h1>BullBear Desk — {html.escape(symbol)} <small>{html.escape(str(m.get('company_name','')))}</small></h1>
<p class="src">Fundamentals: {html.escape(a['fundamentals_source'])} · Prices: {html.escape(a['price_source'])} · {a['generated_date']}</p>
<p>Close <b>${m['last_close']}</b> ({m['price_date']}) · Market cap ${m['market_cap_bn']}bn · P/E {m['pe_ratio']} ·
Revenue growth {m['revenue_growth_yoy_pct']}% · Net margin {m['net_margin_pct']}%</p>
<p class="verdict">Verdict: {s['verdict']} — {s['total']}/100 (confidence {s['confidence_pct']}%)</p>
{bars()}
<h2>Bull case</h2><ul>{li(a['debate']['bull'])}</ul>
<h2>Bear case</h2><ul>{li(a['debate']['bear'])}</ul>
<h2>Risk officer</h2><ul>{li(a['debate']['risk'])}</ul>
<h2>Scenario stress</h2><table><tr><th>Scenario</th><th>Score</th><th>Verdict</th><th>Δ vs base</th></tr>{scen}</table>
<h2>What would change the verdict</h2><ul>{li(s['what_would_change'])}</ul>
<p class="src">Research tooling, not financial advice. Try ?symbol=NVDA, ?symbol=MSFT, ?symbol=TSLA</p>
</body></html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        q = parse_qs(urlparse(self.path).query)
        symbol = (q.get("symbol", ["AAPL"])[0] or "AAPL").upper()
        try:
            body = render(symbol).encode()
            self.send_response(200)
        except Exception as e:  # never crash the demo server
            body = f"<h1>Error analysing {html.escape(symbol)}</h1><p>{html.escape(str(e))}</p>".encode()
            self.send_response(500)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"BullBear Desk on http://localhost:{port}/?symbol=AAPL")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
