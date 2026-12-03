"""Merge round 6 (challenge-weak-plays) into the round 5 result.

Usage: python merge.py base.json challenge_result.json out.json [round]
- killed ids -> status "drop" (kept for the record)
- improved ids -> revised tldr/how and new value
- new plays appended with values
- every scored id gets the round 6 scores and killer (scored together)
- per-product diagnosis and readiness cap attached to offers
"""
import json
import sys

r5 = json.load(open(sys.argv[1], encoding="utf-8"))
r6 = json.load(open(sys.argv[2], encoding="utf-8"))
RND = int(sys.argv[4]) if len(sys.argv) > 4 else 6
TAG = f"r{RND}"

plays = {p["id"]: p for p in r5["final"]}
for p in r6["newPlays"]:
    p = dict(p)
    p["round"] = RND
    plays[p["id"]] = p

imp_vals = {v["id"]: v for v in r6.get("improvedValues", [])}
for r in r6.get("improved", []):
    p = plays.get(r["id"])
    if not p:
        continue
    p["tldr_before_" + TAG] = p.get("tldr")
    p["tldr"] = r["revised_tldr"]
    if r.get("revised_how"):
        p["how"] = r["revised_how"]
    if r["id"] in imp_vals:
        p["value"] = imp_vals[r["id"]]
    p[TAG] = "improved: " + r.get("note", "")

for r in r6.get("rechecks", []):
    p = plays.get(r["id"])
    if p and r["verdict"] == "keep":
        p[TAG] = "kept: " + r.get("note", "")

for i in r6.get("killed", []):
    p = plays.get(i)
    if p:
        p["status"] = "drop"
        note = next((r.get("note", "") for r in r6.get("rechecks", []) if r["id"] == i and r["verdict"] == "kill"), "")
        p[TAG] = "killed: " + note

for s in r6.get("scores", []):
    p = plays.get(s["id"])
    if not p:
        continue
    p["scores_before_" + TAG] = p.get("scores")
    p["killer_before_" + TAG] = p.get("killer")
    p["scores"] = {k: s.get(k) for k in ("money", "money_why", "speed", "speed_why", "edge", "edge_why")}
    p["killer"] = s["killer"]

diag = {c["product"]: c for c in r6.get("challenges", [])}
for o in r5["offers"]:
    c = diag.get(o["product"])
    if c:
        o["diagnosis"] = c["diagnosis"]
        o["readiness_cap"] = c["readiness_cap"]

out = dict(r5)
out["final"] = sorted(plays.values(), key=lambda p: -(p.get("killer") or 0))
out["synthesis_" + TAG] = r6.get("synthesis", "")
out["latest_round"] = RND
out["counts_" + TAG] = {"new": len(r6["newPlays"]), "improved": len(r6.get("improved", [])), "killed": len(r6.get("killed", [])), "scored": len(r6.get("scores", []))}
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False)
print("plays", len(out["final"]), out["counts_" + TAG])
