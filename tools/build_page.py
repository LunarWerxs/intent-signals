"""Build the public intent-signals page (round 5+: per-product tags, offers, dropdown filters).

Usage: python build_page.py result.json index.html template.html
result.json = workflow result {final:[...], offers:[...], synthesis:"md"} plus optional "updated".
"""
import html
import json
import sys

import markdown

d = json.load(open(sys.argv[1], encoding="utf-8"))

# key: (display name, company group). Order = dropdown order.
PRODUCTS = {
    "connections-crm": ("Connections CRM", "Connections"),
    "myconnect": ("MyConnect Card", "Connections"),
    "events": ("Connections Events", "Connections"),
    "connections-platform": ("Connections platform and logins", "Connections"),
    "pay": ("Connections Pay", "Connections"),
    "learn": ("Learn and Lift", "Connections"),
    "accap": ("Accredited Capitalists", "Connections"),
    "sagethumbs": ("SageThumbs 2K", "Lunarwerx"),
    "codex-forecast": ("Codex Forecast", "Lunarwerx"),
    "model-odds": ("Model Odds", "Lunarwerx"),
    "agenthydra": ("AgentHydra", "Lunarwerx"),
    "monkeywerx": ("MonkeyWerx", "Lunarwerx"),
    "vectormagik": ("VectorMagik", "Lunarwerx"),
    "quickdictate": ("QuickDictate", "Lunarwerx"),
    "watcharr": ("Watcharr", "Lunarwerx"),
    "askarr": ("Askarr", "Lunarwerx"),
    "promptr": ("PromptR", "Lunarwerx"),
    "couchbuddy": ("CouchBuddy", "Lunarwerx"),
    "anatomyof": ("AnatomyOf", "Lunarwerx"),
    "rolodexter": ("RoloDexter", "Lunarwerx"),
    "normwind": ("NormWind", "Lunarwerx"),
    "repoyeti": ("RepoYeti", "Lunarwerx"),
    "glimmer": ("Glimmer Anti-Cheat", "Lunarwerx"),
    "packingbuddy": ("Packing Buddy", "Buddy line"),
    "raisebuddy": ("Raise Buddy", "Buddy line"),
    "postalbuddy": ("Postal Buddy", "Buddy line"),
    "benefitbuddy": ("Benefit Buddy", "Buddy line"),
    "billingbuddy": ("Billing Buddy", "Buddy line"),
    "radiologistbuddy": ("Radiologist Buddy", "Buddy line"),
    "reelbuddy": ("Reel Buddy", "Buddy line"),
    "operatorlink": ("OperatorLink", "Buddy line"),
    "fixembed": ("FixEmbed", "Jacob"),
    "ftw-foundation": ("Future That Works Foundation", "Causes"),
    "radiology-research": ("Radiology cancer research", "Causes"),
}
# Researched but not pushed yet (owner, 2026-12-02): kept in the private log only.
HOLD = {"devwebui", "mgai", "mcpmypc"}

STATUS = {"live", "works", "fix", "unc", "held", "drop"}


def slim(p):
    v = p.get("value") or {}
    s = p.get("scores") or {}
    raw = p.get("products", [])
    if raw and raw[0] in HOLD:
        return None
    prods = [k for k in raw if k in PRODUCTS]
    return {
        "id": p["id"], "t": p["title"], "d": p["tldr"], "p": prods, "w": p.get("where", []),
        "src": p.get("source", ""), "r": p.get("risk") or ((p.get("grey") or "") + " risk"),
        "st": p.get("status") if p.get("status") in STATUS else "unc", "k": p.get("killer", 0),
        "m": s.get("money", 0), "sp": s.get("speed", 0), "e": s.get("edge", 0), "why": s.get("money_why", ""),
        "lo": v.get("y1_low", 0), "mid": v.get("y1_mid", 0), "hi": v.get("y1_high", 0),
        "mo": v.get("y1_mid_with_offer", v.get("y1_mid", 0)), "ceil": v.get("ceiling_3y_usd", 0),
        "days": v.get("days_to_first_dollar", 0), "hrs": v.get("hours_per_week", 0), "math": v.get("math", ""),
        "new": p.get("round") == d.get("latest_round", 6),
        "rule": p.get("ruling_conflict", ""), "earlier": p.get("origin") == "earlier work",
    }


rows = [r for r in (slim(p) for p in d["final"]) if r is not None]
n_hold = len(d["final"]) - len(rows)
held = [r for r in rows if not r["p"]]
rows = [r for r in rows if r["p"]]
offers = [o for o in d.get("offers", []) if o.get("product") in PRODUCTS]
offers.sort(key=lambda o: -(o.get("ltv_with_offer_usd") or 0))
offer_rows = [{
    "k": o["product"], "n": PRODUCTS[o["product"]][0], "g": PRODUCTS[o["product"]][1],
    "now": o.get("current_price", ""), "ltv": o.get("current_ltv_usd", 0), "offer": o.get("recommended_offer", ""),
    "ladder": o.get("price_ladder", ""), "ltvo": o.get("ltv_with_offer_usd", 0), "ready": o.get("readiness_note", ""),
    "wins": o.get("quick_wins", []), "diag": o.get("diagnosis", ""), "cap": o.get("readiness_cap", ""),
} for o in offers]
import re as _re
for o in offer_rows:
    parts = [x.strip(" -:") for x in _re.split(r"(?<=[.;:])\s+|\n+", o["now"].strip()) if x.strip(" -:")]
    useful = [x for x in parts if not x.upper().startswith(("VERIFIED", "UNVERIFIED", "NOTE"))]
    priced = [x for x in useful if _re.search(r"\$\d|free|not sold|no price|none", x, _re.I)]
    first = (priced or useful or parts or [""])[0]
    o["now"] = first if len(first) <= 140 else first[:137].rstrip() + "..."
prod_list = [[k, n, g] for k, (n, g) in PRODUCTS.items()]
top10 = sorted(rows, key=lambda r: -r["k"])[:10]
plan_md = d.get("plan_public_latest", "") or d.get("synthesis_r6_public", "")
plan_md += "\n\n" + (d.get("synthesis_public") or d.get("synthesis", ""))
EMAIL_RE = _re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
synth_html = EMAIL_RE.sub("[email]", markdown.markdown(plan_md, extensions=["tables"]))
J = lambda x: EMAIL_RE.sub("[email]", json.dumps(x, ensure_ascii=False)).replace("</", "<\\/")
T = open(sys.argv[3], encoding="utf-8").read()
out = (T.replace("__DATA__", J(rows)).replace("__OFFERS__", J(offer_rows)).replace("__PRODUCTS__", J(prod_list))
       .replace("__UPDATED__", html.escape(d.get("updated", ""))).replace("__COUNT__", str(len(rows)))
       .replace("__NEW__", str(sum(r["new"] for r in rows))).replace("__NPROD__", str(len({k for r in rows for k in r["p"]})))
       .replace("__TOP10__", f"${sum(r['mid'] for r in top10):,.0f}").replace("__TOP10O__", f"${sum(r['mo'] for r in top10):,.0f}")
       .replace("__UNBLOCK__", markdown.markdown(d.get("unblock_md", "").replace("- [ ] ", "- <input type=\"checkbox\"> "), extensions=["tables"]))
       .replace("__EARLIER__", markdown.markdown(d.get("earlier_md", ""), extensions=["tables"]))
       .replace("__SYNTH__", synth_html))
open(sys.argv[2], "w", encoding="utf-8").write(out)
print("rows", len(rows), "held product plays", n_hold, "untagged", len(held), "offers", len(offer_rows))
