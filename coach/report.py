"""Readiness scoring: topic mastery with 14-day recency decay, dirt, first-AC latency, trap frequency."""

from __future__ import annotations

import time
from collections import Counter
from statistics import mean, median

from coach.config import HIDDEN_DIR, PACK_DIR
from coach.ledger import HALF_LIFE_DAYS, HINT_DIRT, SAMPLE_AC, final_verdict  # HINT_DIRT: re-exported for callers
from coach.topics import TOPIC_IDS, TOPICS

PENALTY_PER_FAIL = 20
CLEAN_WEIGHT, DIRTY_WEIGHT = 1.0, 0.5


def pack_ids() -> list[str]:
    if not PACK_DIR.is_dir():
        return []
    return sorted(p.name for p in PACK_DIR.iterdir() if (p / HIDDEN_DIR / "meta.json").is_file())


def analyze(events: list[dict], now: float | None = None) -> dict:
    """Fold the ledger into mastery per topic bucket plus dirt, latency and trap statistics."""
    now = time.time() if now is None else now
    attempts: dict[tuple, dict] = {}
    traps: Counter = Counter()
    for event in events:
        if event.get("type") not in ("submission", "hint"):
            continue
        state = attempts.setdefault((event.get("session"), event["problem"]), {
            "session": event.get("session") or "-", "problem": event["problem"], "topics": [],
            "ac": None, "fails": 0, "hints": [], "first": event["ts"]})
        state["topics"] = event.get("topics") or state["topics"]
        if state["ac"] is not None:
            continue  # only what happened before the first AC counts as dirt
        if event["type"] == "hint":
            state["hints"].append(event["tier"])
            continue
        verdict = final_verdict(event)
        if verdict == SAMPLE_AC:
            continue  # samples passed: not solved, not dirt
        if verdict == "AC":
            state["ac"] = event
        else:
            state["fails"] += 1
            if event.get("trap"):
                traps[event["trap"]] += 1

    weights = Counter()
    solved = Counter()
    first_ac, dirtied, penalty = [], 0, 0
    for state in attempts.values():
        dirt = PENALTY_PER_FAIL * state["fails"] + sum(HINT_DIRT[t] for t in state["hints"])
        penalty += dirt
        dirtied += dirt > 0
        ac = state["ac"]
        if ac is None:
            continue
        first_ac.append(ac["elapsed_min"])
        weight = (CLEAN_WEIGHT if dirt == 0 else DIRTY_WEIGHT) * 0.5 ** ((now - ac["ts"]) / 86400 / HALF_LIFE_DAYS)
        for topic in state["topics"]:
            weights[topic] += weight
            solved[topic] += 1

    buckets = {tid: {"weight": round(weights[tid], 3), "solved": solved[tid],
                     "mastery": round(100 * (1 - 0.5 ** weights[tid]))} for tid in TOPIC_IDS}
    attempted = len(attempts)
    dirt_rate = dirtied / attempted if attempted else 0.0
    score = round(mean(b["mastery"] for b in buckets.values()) * (1 - 0.25 * dirt_rate))
    solved_packs = {pid for (_, pid), state in attempts.items() if state["ac"]}
    nxt = None
    for pid in pack_ids():
        if pid not in solved_packs:
            nxt = ("pack", pid)
            break
    if nxt is None:
        nxt = ("topic", min(TOPIC_IDS, key=lambda t: (buckets[t]["mastery"], TOPIC_IDS.index(t))))
    return {"buckets": buckets, "attempts": sorted(attempts.values(), key=lambda s: s["first"]),
            "attempted": attempted, "solved": len(first_ac), "dirtied": dirtied, "dirt_rate": dirt_rate,
            "penalty": penalty, "first_ac": first_ac, "traps": traps, "score": score, "next_drill": nxt}


def next_drill_command(analysis: dict) -> str:
    kind, value = analysis["next_drill"]
    return f"python3 -m coach drill --{kind} {value}"


def render_markdown(events: list[dict], session: dict | None = None, elapsed_min: float | None = None, now: float | None = None) -> str:
    from coach.judge import TRAP_LABELS
    from coach.ledger import clock_text, progress_text, session_summary

    a = analyze(events, now)
    out = ["# ICPC Contest Readiness Report", "",
           f"_Generated {time.strftime('%Y-%m-%d %H:%M')} · mastery half-life {HALF_LIFE_DAYS} days_", "",
           "## 14-Day Contest Readiness Score", "",
           f"**{a['score']} / 100** = mean topic mastery x (1 - 0.25 x Dirt Rate)", "",
           f"**Next Recommended Drill:** `{next_drill_command(a)}`", ""]
    if session:
        if session.get("clock") == "pending":
            state = "clock not started (`python3 -m coach start`)"
        else:
            remaining = session["minutes"] - (elapsed_min or 0)
            state = "OVER TIME" if remaining < 0 else f"{clock_text(remaining)} remaining"
            state = f"{clock_text(elapsed_min or 0)} elapsed, {state}"
        out += [f"Active session: **{session['name']}** ({session['kind']}, {session['minutes']} min) — {state}.", ""]
    out += ["## Topic Buckets", "", "| Bucket | Mastery | Decayed weight | Solved |", "|---|---:|---:|---:|"]
    out += [f"| {title} | {a['buckets'][tid]['mastery']} | {a['buckets'][tid]['weight']} | {a['buckets'][tid]['solved']} |"
            for tid, title in TOPICS]
    out += ["", "## Dirt & Penalty", "",
            f"- Dirt Rate: **{a['dirt_rate']:.0%}** ({a['dirtied']} of {a['attempted']} attempted problems needed a failed submission or a tier-2+ hint)",
            f"- Penalty dirt: **+{a['penalty']} min** (+20 per failed submission, +5 per tier-2 or tier-3 hint)",
            f"- Solved: {a['solved']} / {a['attempted']} attempted", ""]
    if a["first_ac"]:
        out += ["## First-AC Latency", "",
                f"- Mean **{mean(a['first_ac']):.1f} min**, median **{median(a['first_ac']):.1f} min**, "
                f"fastest **{min(a['first_ac']):.1f} min**, slowest **{max(a['first_ac']):.1f} min**", ""]
    out += ["## Python-ACM Trap Frequency", "", "| Trap | Count |", "|---|---:|"]
    traps = a["traps"]
    out += [f"| {TRAP_LABELS[trap]} | {count} |" for trap, count in traps.most_common()] or ["| _none recorded_ | 0 |"]
    if a["attempts"]:
        out += ["", "## Attempts", "", "| Session | Problem | Result | First AC (min) | Dirt (min) |", "|---|---|---|---:|---:|"]
        for s in reversed(a["attempts"][-12:]):
            dirt = PENALTY_PER_FAIL * s["fails"] + sum(HINT_DIRT[t] for t in s["hints"])
            result = f"AC (clean)" if s["ac"] and dirt == 0 else ("AC (dirty)" if s["ac"] else "unsolved")
            out.append(f"| {s['session']} | {s['problem']} | {result} | {s['ac']['elapsed_min'] if s['ac'] else '-'} | +{dirt} |")
    if session:
        out += ["", "## Current Session", "", "| Problem | Status | Dirt (min) |", "|---|---|---:|"]
        for pid, s in session_summary([e for e in events if e.get("session") == session["name"]]).items():
            status = progress_text(s)
            out.append(f"| {pid} | {status} | +{s['dirt']} |")
    return "\n".join(out) + "\n"
