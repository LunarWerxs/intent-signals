"""Build (1) the page's Earlier work tab markdown and (2) the CrAInium hub doc.

Usage: python hub.py merged8.json unblock.md earlier_tab.md hub.md
"""
import json
import re
import sys
from collections import defaultdict

d = json.load(open(sys.argv[1], encoding="utf-8"))
unblock = open(sys.argv[2], encoding="utf-8").read()
c = d["consolidated_r8"]
HOLD = {"devwebui", "mgai", "mcpmypc"}
M = lambda n: f"${(n or 0):,.0f}"
clean = lambda s: re.sub(r"\b(?:INC-[A-Z0-9]+|\d{6,})\b", "", s or "").replace("  ", " ").strip()

# ---------- page tab (public-safe: titles, states, aggregate results) ----------
T = ["**Your earlier marketing work, consolidated.** Everything MonkeyWerx, GibbonWerx, the launch posts and the Connections growth docs already did, in one place. Plays it adds are on the Plays tab, tagged \"from earlier work\".\n"]
T.append("### What already ran, and what happened\n")
T += [f"- **{x['title']}** — {clean(x['summary'])}" for x in c["results"]]
T.append("\n### Outreach channels and their state\n")
T += [f"- **{x['title']}** — {x['status']}" for x in c["channels"]]
T.append("\n### Grants, credits and free programs\n")
T += [f"- **{clean(x['title'])}** — {clean(x['status'])}" for x in c["grants"]]
T.append("\n### Ready-made assets\n")
T += [f"- **{x['title']}** — {x['status']}" for x in c["assets"]]
open(sys.argv[3], "w", encoding="utf-8").write("\n".join(T) + "\n")

# ---------- hub doc (private, complete) ----------
plays = [p for p in d["final"] if p.get("products")]
live = [p for p in plays if p["products"][0] not in HOLD and p.get("status") not in ("drop", "held")]
heldp = [p for p in plays if p.get("status") == "held"]
byp = defaultdict(list)
for p in live:
    byp[p["products"][0]].append(p)
H = ["---", "title: Marketing hub: every play, channel, grant, ruling and result in one place",
     "description: The single entry point for all customer, user and donor acquisition across the owner's products: the owner unblock checklist, standing rulings, channels, grants and free programs, results, assets, the best plays per product and where every detail lives. Consolidates the intent-signals research (rounds 1-8) with earlier MonkeyWerx, GibbonWerx and Connections growth work.",
     "kind: reference", "owner: michael", "status: active", "updated: 2026-12-02", "---", "",
     "# Marketing hub", "",
     "Start here. This page is the index; details live in the linked docs. Public TL;DR page: https://lunarwerxs.github.io/intent-signals/ (repo LunarWerxs/intent-signals). Private data backup: LunarWerxs/intent-signals-private.", "",
     "## Where everything lives", "",
     "| What | Where |", "| --- | --- |",
     "| Research log, method, every round | `docs/research/intent-signals.md` (this repo) |",
     "| Offers and prices per product | `docs/research/intent-signals-r5-offers.md` |",
     "| All plays, rounds 5-7 in full | `docs/research/intent-signals-r5-plays.md`, `-r6-challenge.md`, `-r7-challenge.md` |",
     "| Owner checklist (also below) | `docs/research/intent-signals-owner-checklist.md` |",
     "| Grants doctrine, runs and notes | `docs/gibbonwerx.md`, `docs/gibbonwerx/grants/*` |",
     "| Grants system of record | Studio Grants page (studio.connections.icu/dev/grants) |",
     "| Channel lanes and sending | MonkeyWerx registry (`src/monkeywerx`, `tests/test_channels.py`) |",
     "| Strategy docs | `docs/firehose.md`, `docs/icp.md`, `docs/event-partner-lane.md`, `docs/agents/*` |",
     "| Connections growth facts | lunarwerx/connections `docs/strategy/WHERE_SIGNUPS_COME_FROM.md`, `CODEX_FORECAST_AUDIENCE.md` |",
     "| Data and scripts | backup repo `rounds/*`, `tools/*` (merge, calibrate, build_page) |", "",
     "## Owner unblock checklist", "", unblock.replace("\n### ", "\n### "), "",
     "## Standing rulings (they override any play)", ""]
for x in c["rulings"]:
    H.append(f"- **{x['title']}** ({x['date']}; {x['status']}): {x['summary']} _Source: {x['source']}_")
H += ["", "## Best plays per product (not held, not dropped)", "",
      "| Product | Best plays (killer, year-1 with offer) |", "| --- | --- |"]
for k, ps in sorted(byp.items(), key=lambda kv: -max(p["killer"] or 0 for p in kv[1])):
    ps.sort(key=lambda p: -(p["killer"] or 0))
    H.append(f"| {k} | " + "; ".join(f"#{p['id']} {p['title']} ({p['killer']}, {M((p.get('value') or {}).get('y1_mid_with_offer'))})" + (" ⚠" if p.get("ruling_conflict") else "") for p in ps[:3]) + " |")
H += ["", f"⚠ = conflicts with a ruling; see the play's fix. {len(heldp)} plays are **held** by the Buddy-line ruling (no outreach or launch until Apple lists the app and the owner says go):", ""]
hb = defaultdict(list)
for p in heldp:
    hb[p["products"][0]].append(p)
for k, ps in sorted(hb.items()):
    H.append(f"- **{k}:** " + "; ".join(f"#{p['id']} {p['title']} ({p['killer']})" for p in sorted(ps, key=lambda p: -(p['killer'] or 0))))
H += ["", "## Plays that conflict with a ruling (kept, with the fix)", ""]
for p in [p for p in plays if p.get("ruling_conflicts") and p.get("status") != "held"]:
    for cc in p["ruling_conflicts"]:
        H.append(f"- **#{p['id']} {p['title']}** [{p.get('status')}] — {cc['ruling']}: {cc['how']} Fix: {cc['fix']}")
H += ["", "## Channels", ""] + [f"- **{x['title']}** ({x['date']}): {x['status']}. {x['summary']} Next: {x['next_step']}" for x in c["channels"]]
H += ["", "## Grants, credits and free programs", ""] + [f"- **{x['title']}** ({x['date']}): {x['status']}. {x['summary']} Next: {x['next_step']}" for x in c["grants"]]
H += ["", "## Results so far", ""] + [f"- **{x['title']}** ({x['date']}): {x['summary']}" for x in c["results"]]
H += ["", "## Assets ready to use", ""] + [f"- **{x['title']}** ({x['status']}): {x['summary']} Next: {x['next_step']}" for x in c["assets"]]
H += ["", "## Plays added from earlier work and from rulings", ""]
for p in [p for p in plays if p.get("origin") in ("earlier work", "ruling")]:
    v = p.get("value") or {}
    H.append(f"- **#{p['id']} {p['title']}** ({p['origin']}; killer {p.get('killer')}; {p.get('status')}; y1 with offer {M(v.get('y1_mid_with_offer'))}): {p['tldr']} Source: {p.get('source','')}")
H += ["", "## Earlier results attached to existing plays", ""] + [f"- **#{p['id']} {p['title']}:** {p['earlier_note']}" for p in plays if p.get("earlier_note")]
open(sys.argv[4], "w", encoding="utf-8").write("\n".join(H) + "\n")
print("tab", sum(len(c[k]) for k in ("results", "channels", "grants", "assets")), "hub lines", len(H))
