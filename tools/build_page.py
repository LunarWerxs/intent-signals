"""Build the public TL;DR page from the workflow result.

Usage: python build_page.py data.json out/index.html
data.json = {"final": [...plays...], "synthesis": "markdown", "updated": "2 Dec 2026", "counts": {...}}
"""
import html
import json
import sys

import markdown

data = json.load(open(sys.argv[1], encoding="utf-8"))
plays = data["final"]

STATUS_MAP = {"live": "live", "works": "works", "fix": "fix", "unc": "unc", "drop": "drop"}


def slim(p):
    v = p.get("value") or {}
    s = p.get("scores") or {}
    return {
        "id": p["id"],
        "t": p["title"],
        "d": p["tldr"],
        "f": p.get("fits", []),
        "w": p.get("where", []),
        "src": p.get("source", ""),
        "r": p.get("risk") or (p.get("grey", "") + " risk" if p.get("grey") else ""),
        "st": STATUS_MAP.get(p.get("status", "unc"), "unc"),
        "k": p.get("killer", 0),
        "m": s.get("money", 0),
        "sp": s.get("speed", 0),
        "e": s.get("edge", 0),
        "why": s.get("money_why", ""),
        "lo": v.get("y1_low", 0),
        "mid": v.get("y1_mid", 0),
        "hi": v.get("y1_high", 0),
        "ceil": v.get("ceiling_3y_usd", 0),
        "days": v.get("days_to_first_dollar", 0),
        "hrs": v.get("hours_per_week", 0),
        "math": v.get("math", ""),
        "new": p["id"] > 30,
    }


rows = [slim(p) for p in plays]
top10_mid = sum(r["mid"] for r in sorted(rows, key=lambda r: -r["k"])[:10])
synth_html = markdown.markdown(data.get("synthesis", ""), extensions=["tables"])
n_new = sum(1 for r in rows if r["new"])

TEMPLATE = open(sys.argv[3] if len(sys.argv) > 3 else "template.html", encoding="utf-8").read()
out = (TEMPLATE
       .replace("__DATA__", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/"))
       .replace("__UPDATED__", html.escape(data.get("updated", "")))
       .replace("__COUNT__", str(len(rows)))
       .replace("__NEW__", str(n_new))
       .replace("__TOP10__", f"${top10_mid:,.0f}")
       .replace("__SYNTH__", synth_html))
open(sys.argv[2], "w", encoding="utf-8").write(out)
print("rows", len(rows), "new", n_new, "top10 mid", round(top10_mid))
