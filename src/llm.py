"""OPTIONAL Claude polish — core works fully without any key.

If ANTHROPIC_API_KEY is set, this rewrites the metric-cited debate into
flowing prose. It is instructed to add no numbers that are not already
in the debate. Returns None when no key is set or the call fails.
"""
from __future__ import annotations

import json
import os
import urllib.request


def llm_polish(analysis: dict) -> str | None:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    payload = {"symbol": analysis["symbol"], "metrics": analysis["metrics"],
               "score": analysis["score"], "debate": analysis["debate"]}
    body = json.dumps({
        "model": "claude-sonnet-4-5", "max_tokens": 800,
        "messages": [{"role": "user", "content":
                      "Rewrite this metric-cited bull/bear debate as a lively "
                      "investment-committee exchange. Do not add any number that "
                      "is not present in the data:\n" + json.dumps(payload, indent=2, default=str)}],
    }).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body,
                                 headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                                          "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())["content"][0]["text"]
    except Exception:
        return None
