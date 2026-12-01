"""BullBear Desk — Streamlit app. Run: streamlit run app.py
Deploy free on Streamlit Cloud: point share.streamlit.io at this repo,
main file app.py, no secrets required."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st  # noqa: E402

from src.analysis import analyse  # noqa: E402
from src.memo import memo_html, memo_markdown  # noqa: E402

st.set_page_config(page_title="BullBear Desk", page_icon="🐂", layout="wide")
st.title("🐂🐻 BullBear Desk — Investment-Committee Debate Engine")
st.caption("Real SEC EDGAR fundamentals + live prices. Every argument cites a computed metric. "
           "Research tooling, not financial advice.")

symbol = st.text_input("US ticker", value="AAPL").upper().strip() or "AAPL"
if st.button("Run the debate", type="primary"):
    st.session_state["a"] = analyse(symbol)

a = st.session_state.get("a")
if a:
    m, s = a["metrics"], a["score"]
    st.info(f"Fundamentals: {a['fundamentals_source']} · Prices: {a['price_source']}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Verdict", s["verdict"], f"{s['total']}/100 · conf {s['confidence_pct']}%")
    c2.metric("Last close", f"${m['last_close']}", f"{m['return_3m_pct']}% 3m")
    c3.metric("P/E", m["pe_ratio"], f"P/S {m['ps_ratio']}")
    c4.metric("Revenue growth YoY", f"{m['revenue_growth_yoy_pct']}%", f"net margin {m['net_margin_pct']}%")
    st.subheader("Judge's scorecard")
    for k, v in s["categories"].items():
        st.progress(v / 100, text=f"{k}: {v}/100 (weight {int(s['weights'][k]*100)}%)")
    b, r = st.columns(2)
    with b:
        st.subheader("🐂 Bull case")
        for p in a["debate"]["bull"]:
            st.write(f"- {p}")
        st.subheader("🐻 Bear case")
        for p in a["debate"]["bear"]:
            st.write(f"- {p}")
    with r:
        st.subheader("⚠️ Risk officer")
        for p in a["debate"]["risk"]:
            st.write(f"- {p}")
        st.subheader("What would change the verdict")
        for p in s["what_would_change"]:
            st.write(f"- {p}")
    st.subheader("Scenario stress")
    st.table({sc["name"]: {"Score": sc["total"], "Verdict": sc["verdict"], "Δ": sc["delta_vs_base"]}
              for sc in a["scenarios"]})
    st.download_button("Download committee memo (Markdown)", memo_markdown(a),
                       file_name=f"{a['symbol']}-memo.md")
    st.download_button("Download committee memo (HTML)", memo_html(a),
                       file_name=f"{a['symbol']}-memo.html")
