"""Put a judging round's scores on the previous round's scale and average them.

Usage: python calibrate.py prev_merged.json new_challenge_result.json merged_in.json merged_out.json
For each part (money, speed, edge): fit prev ~ a*new + b on plays judged in both rounds,
map every new score through it (clamped 1-10), then average with the previous round's
score where one exists. Killer = 0.45 money + 0.30 speed + 0.25 edge.
"""
import json
import statistics as st
import sys

prev = {p["id"]: p for p in json.load(open(sys.argv[1], encoding="utf-8"))["final"]}
new = json.load(open(sys.argv[2], encoding="utf-8"))
merged = json.load(open(sys.argv[3], encoding="utf-8"))
killed = set(new.get("killed", []))
PARTS = ("money", "speed", "edge")

fits = {}
for part in PARTS:
    xs, ys = [], []
    for s in new["scores"]:
        p = prev.get(s["id"])
        if p and s["id"] not in killed and p.get("status") != "drop" and (p.get("scores") or {}).get(part) and s.get(part):
            xs.append(s[part])
            ys.append(p["scores"][part])
    a, b = st.linear_regression(xs, ys)
    fits[part] = (a, b, len(xs), st.correlation(xs, ys))

clamp = lambda v: max(1.0, min(10.0, v))
by_id = {p["id"]: p for p in merged["final"]}
for s in new["scores"]:
    p = by_id.get(s["id"])
    if not p:
        continue
    old = (prev.get(s["id"]) or {}).get("scores") or {}
    cal = {}
    for part in PARTS:
        a, b, _, _ = fits[part]
        v = clamp(a * s[part] + b)
        if old.get(part) and prev.get(s["id"], {}).get("status") != "drop":
            v = (v + old[part]) / 2
        cal[part] = round(v, 1)
    sc = dict(p.get("scores") or {})
    sc.update(cal)
    sc["raw_latest"] = {part: s[part] for part in PARTS}
    p["scores"] = sc
    p["killer"] = round(0.45 * cal["money"] + 0.30 * cal["speed"] + 0.25 * cal["edge"], 1)

merged["final"] = sorted(by_id.values(), key=lambda p: -(p.get("killer") or 0))
merged["calibration"] = {k: {"a": round(v[0], 3), "b": round(v[1], 3), "n": v[2], "corr": round(v[3], 3)} for k, v in fits.items()}
json.dump(merged, open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False)
print("calibration", merged["calibration"])
