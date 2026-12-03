"""Round 8: fold in earlier work and apply the owner's standing rulings.

Usage: python merge8.py base.json r8_result.json rulings_check.json missing_scored.json out.json
- adds plays found in earlier work (origin "earlier work") and plays the rulings call for (origin "ruling")
- notes earlier-work links on existing plays
- Buddy-hold conflicts -> status "held"; conflicts whose fix is "drop" -> status "drop";
  other conflicts -> a visible warning with the fix
"""
import json
import sys
from collections import defaultdict

base = json.load(open(sys.argv[1], encoding="utf-8"))
r8 = json.load(open(sys.argv[2], encoding="utf-8"))
chk = json.load(open(sys.argv[3], encoding="utf-8"))
missing = json.load(open(sys.argv[4], encoding="utf-8")).get("plays", [])

plays = {p["id"]: p for p in base["final"]}
for p in r8["newPlays"]:
    plays[p["id"]] = dict(p)
next_id = max(plays) + 1
for m in missing:
    s = {"money": m["money"], "speed": m["speed"], "edge": m["edge"], "money_why": m.get("why", "")}
    plays[next_id] = {
        "id": next_id, "round": 8, "origin": "ruling", "title": m["title"], "tldr": m["tldr"],
        "products": m["products"], "where": m["where"], "status": m.get("status", "works"),
        "source": "Your standing ruling", "grey": "low", "scores": s,
        "killer": round(0.45 * m["money"] + 0.30 * m["speed"] + 0.25 * m["edge"], 1),
        "value": {k: m.get(k, 0) for k in ("y1_low", "y1_mid", "y1_high", "y1_mid_with_offer", "ceiling_3y_usd", "days_to_first_dollar", "hours_per_week", "math")},
    }
    next_id += 1

for link in r8["consolidated"].get("links", []):
    p = plays.get(link["play_id"])
    if p:
        p["earlier_note"] = (p.get("earlier_note", "") + " " + link["note"]).strip()

by_play = defaultdict(list)
for c in chk["conflicts"]:
    by_play[c["id"]].append(c)
held = dropped = warned = 0
for pid, cs in by_play.items():
    p = plays.get(pid)
    if not p:
        continue
    p["ruling_conflicts"] = cs
    if any("Buddy apps" in c["ruling"] for c in cs):
        p["status"] = "held"
        p["ruling_conflict"] = "Buddy-line hold: no outreach or launch until Apple lists the app and you say go."
        held += 1
    elif any(c["fix"].strip().lower().rstrip(".") == "drop" for c in cs):
        p["status"] = "drop"
        p["ruling_conflict"] = "; ".join(f'{c["ruling"]}: {c["how"]}' for c in cs)
        dropped += 1
    else:
        p["ruling_conflict"] = " ".join(f'{c["ruling"].split(";")[0]}. Fix: {c["fix"]}' for c in cs)
        warned += 1
for s in chk.get("supported", []):
    p = plays.get(s["id"])
    if p:
        p.setdefault("ruling_support", []).append(s["ruling"])

out = dict(base)
out["final"] = sorted(plays.values(), key=lambda p: -(p.get("killer") or 0))
out["latest_round"] = 8
out["consolidated_r8"] = r8["consolidated"]
json.dump(out, open(sys.argv[5], "w", encoding="utf-8"), ensure_ascii=False)
print("plays", len(out["final"]), "held", held, "dropped", dropped, "warned", warned, "added", len(r8["newPlays"]) + len(missing))
