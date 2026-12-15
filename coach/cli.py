"""Command line interface: ``python3 -m coach <command>`` (stdlib only, fully offline)."""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from pathlib import Path

from coach import scaffold
from coach.config import HIDDEN_DIR, PACK_DIR, CoachRoot
from coach.judge import (CaseResult, JudgeError, PENALTY_PER_FAIL, TRAP_LABELS, format_counterexample, load_meta,
                         run_samples, stress, tier_summary)
from coach.ledger import (HINT_DIRT, Ledger, SAMPLE_AC, clock_pair, clock_text, elapsed_minutes, progress_text,
                          session_summary)
from coach.report import analyze, next_drill_command, pack_ids, render_markdown
from coach.topics import TOPIC_IDS, is_topic

TIER_NAMES = {1: "invariant question", 2: "structure keyword", 3: "minimal diff"}
ROUNDS = 10


def _root(args) -> CoachRoot:
    return CoachRoot(Path(args.root) if getattr(args, "root", None) else None)


def _resolve_problem(root: CoachRoot, ledger: Ledger, ref: str | None) -> Path:
    session = ledger.active_session()
    if ref:
        candidate = Path(ref)
        if candidate.is_dir():
            return candidate.resolve()
        if session:
            match = root.session_dir(session["name"]) / ref
            if match.is_dir():
                return match
        if (PACK_DIR / ref).is_dir():
            raise JudgeError(f"'{ref}' is a bundled problem: start it with `python3 -m coach drill --pack {ref}`")
        raise JudgeError(f"problem folder '{ref}' not found")
    if not session:
        raise JudgeError("no active session: run `python3 -m coach init-contest` or `coach drill` first, or pass --problem DIR")
    problems = root.problem_dirs(session["name"])
    if len(problems) != 1:
        raise JudgeError("several problems in this session: pass --problem " + " | ".join(p.name for p in problems))
    return problems[0]


def _recording_session(root: CoachRoot, ledger: Ledger, problem_dir: Path) -> dict | None:
    """The active session, but only when the problem folder lives inside that session's workspace.

    A folder from another session or from outside the workspace is judged as sessionless: nothing
    is recorded, so it can neither credit an AC nor add dirt to the active session.
    """
    session = ledger.active_session()
    if session and problem_dir.resolve().is_relative_to(root.session_dir(session["name"]).resolve()):
        return session
    return None


def _start(ledger: Ledger, kind: str, name: str, minutes: int, problems: list[str], authored: bool = False) -> dict:
    """Start a session. Authored problems get a pending clock that `coach start` activates at handover."""
    wall, mono = clock_pair()
    event = {"type": "session_start", "kind": kind, "name": name, "minutes": minutes,
             "problems": problems, "wall": wall, "mono": mono}
    if authored:
        event["clock"] = "pending"
    return ledger.append(event)


def _unique_name(root: CoachRoot, base: str) -> str:
    name, suffix = base, 1
    while root.session_dir(name).exists():
        suffix += 1
        name = f"{base}-{suffix}"
    return name


def cmd_init_contest(args, root, ledger) -> int:
    name = _unique_name(root, args.name)
    session_dir = root.session_dir(name)
    session_dir.mkdir(parents=True)
    ids = []
    if args.pack:
        for pid in pack_ids():
            scaffold.copy_pack(PACK_DIR / pid, session_dir / pid)
            ids.append(pid)
    else:
        topics = (args.topics or "").split(",") if args.topics else [""] * args.problems
        if len(topics) != args.problems or not all(t == "" or is_topic(t) for t in topics):
            raise JudgeError(f"--topics needs {args.problems} comma-separated ids from: {', '.join(TOPIC_IDS)}")
        for i, topic in enumerate(topics, 1):
            pid = f"{chr(64 + i)}"
            scaffold.new_problem(session_dir / pid, pid, f"Problem {pid}", [topic] if topic else [])
            ids.append(pid)
    _start(ledger, "contest", name, args.minutes, ids, authored=not args.pack)
    print(f"Session '{name}' started: {args.minutes} min on the clock.")
    if not args.pack:
        print("The clock waits while you author: verify every problem, then run python3 -m coach start at handover.")
    print("Problems: " + ", ".join(str(session_dir / pid) for pid in ids))
    print("Open statement.md in each problem folder; never open _coach/ (hidden tests and hints).")
    print("Write main.py, then: python3 -m coach test --problem <folder>   and   python3 -m coach stress --problem <folder>")
    return 0


def cmd_drill(args, root, ledger) -> int:
    name = _unique_name(root, f"drill-{time.strftime('%Y%m%d-%H%M%S')}")
    session_dir = root.session_dir(name)
    if not args.pack and not args.topic:
        kind, value = analyze(ledger.events)["next_drill"]
        if kind == "pack":
            args.pack = value
        else:
            args.topic = value
    if args.pack:
        if args.pack not in pack_ids():
            raise JudgeError(f"unknown bundled problem '{args.pack}'; available: {', '.join(pack_ids())}")
        session_dir.mkdir(parents=True)
        scaffold.copy_pack(PACK_DIR / args.pack, session_dir / args.pack)
        pid = args.pack
    else:
        if not is_topic(args.topic):
            raise JudgeError(f"unknown topic '{args.topic}'; pick from: {', '.join(TOPIC_IDS)}")
        pid = "drill"  # neutral id: the folder name is printed and must not reveal the topic
        scaffold.new_problem(session_dir / pid, pid, "Drill", [args.topic], args.minutes)
    _start(ledger, "drill", name, args.minutes, [pid], authored=not args.pack)
    problem_dir = session_dir / pid
    print(f"Drill '{name}' started: {args.minutes} min on the clock.")
    print(f"Problem: {problem_dir}")
    if args.pack:
        print("Open statement.md; never open _coach/. Write main.py, then: python3 -m coach test")
    else:
        # The topic is coach-only (it lives in _coach/meta.json) and is never printed here.
        print("Coach: author this problem per skills/contest-coach/SKILL.md (statement.md, samples/, _coach/*),")
        print("        validate it with: python3 -m coach verify --problem " + str(problem_dir))
        print("        then run python3 -m coach start and hand statement.md to the contestant.")
    return 0


def _print_case(case, label: str) -> None:
    tag = f"   [{TRAP_LABELS[case.trap]}]" if case.trap else ""
    print(f"{label:<30} {case.verdict:<4} {case.wall:6.2f}s {case.rss >> 20:4d} MB{tag}")
    if case.detail:
        print(f"    {case.detail}")
    if case.counterexample is not None:
        print("--- counterexample input (only the input is shown) ---")
        print(format_counterexample(case.counterexample))
        print("---")


def _record(ledger: Ledger, session, pid: str, meta: dict, case, mode: str, enabled: bool = True) -> None:
    if session is None or not enabled:
        return
    verdict = SAMPLE_AC if mode == "test" and case.verdict == "AC" else case.verdict
    ledger.append({"type": "submission", "session": session["name"], "problem": pid, "topics": meta.get("topics", []),
                   "verdict": verdict, "trap": case.trap, "mode": mode, "penalty": 0 if case.verdict == "AC" else PENALTY_PER_FAIL,
                   "elapsed_min": round(elapsed_minutes(session), 2), "wall": round(case.wall, 3), "rss_mb": case.rss >> 20})


def cmd_test(args, root, ledger) -> int:
    problem_dir = _resolve_problem(root, ledger, args.problem)
    meta = load_meta(problem_dir)
    cases = run_samples(problem_dir, args.tl, args.ml)
    for case in cases:
        _print_case(case, f"{problem_dir.name} {case.name}")
    overall = next((c for c in cases if c.verdict != "AC"), None)
    verdict = overall.verdict if overall else "AC"
    _record(ledger, _recording_session(root, ledger, problem_dir), problem_dir.name, meta, overall or cases[-1], "test", not args.no_record)
    if verdict != "AC":
        print(f"Verdict: {verdict}   penalty +{PENALTY_PER_FAIL}")
        return 1
    print(f"Verdict: {SAMPLE_AC}   samples passed ({len(cases)} cases); the final verdict comes from `coach stress`")
    return 0


def cmd_stress(args, root, ledger) -> int:
    problem_dir = _resolve_problem(root, ledger, args.problem)
    meta = load_meta(problem_dir)
    seeds = [int(s) for s in args.seeds.split(",")] if args.seeds else None
    if args.rounds <= 0:
        raise JudgeError(f"--rounds must be a positive integer (got {args.rounds})")
    report = stress(problem_dir, seeds, args.tl, args.ml, rounds=args.rounds)
    for seed, tier, label, verdict, wall, rss in report.rows:
        print(f"seed {seed:<3} {label:<40} {verdict:<4} {wall:6.2f}s {rss >> 20:4d} MB")
    if report.oracle_error:
        print(report.oracle_error)
        return 2
    print("--- worst case per tier (wall time / peak RSS) ---")
    for tier, stats in tier_summary(report.rows).items():
        print(f"{tier:<8} {stats['wall']:6.2f}s {stats['rss'] >> 20:4d} MB")
    session = _recording_session(root, ledger, problem_dir)
    if report.ok:
        seed, tier, label, verdict, wall, rss = report.rows[-1]
        _record(ledger, session, problem_dir.name, meta, CaseResult("stress", "AC", None, wall, rss), "stress", not args.no_record)
        print(f"Verdict: AC   {len(report.rows)} random cases passed")
        return 0
    _print_case(report.failure, f"{problem_dir.name} {report.failure.name}")
    _record(ledger, session, problem_dir.name, meta, report.failure, "stress", not args.no_record)
    print(f"Verdict: {report.failure.verdict}   penalty +{PENALTY_PER_FAIL}")
    return 1


def cmd_verify(args, root, ledger) -> int:
    """Coach-only: check that an authored problem is consistent (reference passes samples and stress)."""
    if bool(args.problem) == bool(args.folder):
        raise JudgeError("pass the problem folder once: `coach verify <folder>` or `coach verify --problem <folder>`")
    problem_dir = Path(args.folder or args.problem).resolve()
    reference = problem_dir / HIDDEN_DIR / "sol.py"
    failed = None
    for case in run_samples(problem_dir, args.tl, args.ml, script=reference):
        _print_case(case, f"samples {case.name}")
        failed = failed or (case if case.verdict != "AC" else None)
    if failed:
        print(f"{failed.name}: reference solution got {failed.verdict} (check samples/*.ans against the oracle)")
        return 1
    seeds = [int(s) for s in args.seeds.split(",")] if args.seeds else None
    report = stress(problem_dir, seeds, args.tl, args.ml, script=reference, rounds=args.rounds)
    if not report.ok:
        if report.failure:
            _print_case(report.failure, f"reference {report.failure.name}")
        print(report.oracle_error or "reference solution rejected")
        return 1
    print(f"OK: reference solution passes the samples and matches the oracle on {len(report.rows)} seeds")
    return 0


def cmd_start(args, root, ledger) -> int:
    """Activate the clock of a session that was created with coach-authored problems."""
    session = ledger.active_session()
    if session is None:
        raise JudgeError("no active session: run `python3 -m coach init-contest` or `coach drill` first")
    if session.get("clock") != "pending":
        print(f"Session '{session['name']}' already has a running clock; it is not reset.")
        return 0
    wall, mono = clock_pair()
    ledger.append({"type": "clock_start", "session": session["name"], "wall": wall, "mono": mono})
    print(f"Session '{session['name']}': clock started, {session['minutes']} min on the clock.")
    return 0


def cmd_hint(args, root, ledger) -> int:
    problem_dir = _resolve_problem(root, ledger, args.problem)
    session = _recording_session(root, ledger, problem_dir)  # None: sessionless, nothing is logged
    pid = problem_dir.name
    used = max([e["tier"] for e in ledger.events if e["type"] == "hint" and e["problem"] == pid
                and e.get("session") == (session or {}).get("name")], default=0)
    # Without --tier: the next tier that was not served yet (1 -> 2 -> 3); --tier N replays a served tier.
    tier = args.tier or used + 1
    if tier > max(TIER_NAMES):
        print(f"All {len(TIER_NAMES)} hint tiers for '{pid}' were served; pass --tier N to replay one.")
        return 2
    if tier > used + 1:
        print(f"Tier {tier} is locked: request tier {used + 1} first (one tier per request).")
        return 2
    hints = json.loads((problem_dir / HIDDEN_DIR / "hints.json").read_text(encoding="utf-8"))
    meta = load_meta(problem_dir)
    served = bool(session) and tier == used + 1  # a newly served tier is logged; a replay is not
    # Dirt is charged only while it can still count: after the problem's first AC a hint is free.
    solved = bool(session) and session_summary(ledger.of_session(session["name"])).get(pid, {}).get("ac_min") is not None
    if served:
        ledger.append({"type": "hint", "session": session["name"], "problem": pid, "topics": meta.get("topics", []),
                       "tier": tier, "elapsed_min": round(elapsed_minutes(session), 2)})
    print(f"Hint tier {tier} ({TIER_NAMES[tier]}):")
    print(hints.get(str(tier)) or "(the coach has not authored this tier)")
    if served and not solved and HINT_DIRT[tier]:
        print(f"Dirt +{HINT_DIRT[tier]} min recorded.")
    return 0


def cmd_status(args, root, ledger) -> int:
    session = ledger.active_session()
    if session:
        if session.get("clock") == "pending":
            state = f"clock starts with `python3 -m coach start` ({session['minutes']} min)"
        else:
            elapsed = elapsed_minutes(session)
            remaining = session["minutes"] - elapsed
            state = "OVER TIME" if remaining < 0 else f"{clock_text(remaining)} remaining"
            state = f"{clock_text(elapsed)} elapsed, {state}"
        print(f"Session: {session['name']} ({session['kind']}, {session['minutes']} min)  {state}")
        for pid, s in session_summary([e for e in ledger.events if e.get("session") == session["name"]]).items():
            print(f"  {pid:<10} {progress_text(s):<24} dirt +{s['dirt']}")
    else:
        print("No active session.")
    a = analyze(ledger.events)
    subs = [e for e in ledger.events if e["type"] == "submission"]
    if subs or a["penalty"]:
        # The penalty comes from analyze(): same rules as `coach report` (paid hints count, post-AC failures do not).
        tally = Counter(e["verdict"] for e in subs)
        parts = [f"{len(subs)} submissions (" + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())) + ")"] if subs else []
        print("Ledger: " + " · ".join([*parts, f"penalty +{a['penalty']} min"]))
    print(f"Readiness: {a['score']}/100 · next drill: {next_drill_command(a)}")
    return 0


def cmd_report(args, root, ledger) -> int:
    session = ledger.active_session()
    print(render_markdown(ledger.events, session, elapsed_minutes(session) if session else None))
    return 0


def _parser() -> argparse.ArgumentParser:
    # --root is accepted before or after the subcommand; the subparser default must not clobber the first one.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", default=argparse.SUPPRESS)
    parser = argparse.ArgumentParser(prog="python3 -m coach", description="Local ACM/ICPC judge and contest coach (offline, stdlib only).")
    parser.add_argument("--root", help="coach data directory (default: the coach/ package folder)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init-contest", parents=[common], help="start a timed contest in a fresh workspace")
    p.add_argument("name")
    p.add_argument("--minutes", type=int, default=90)
    p.add_argument("--pack", action="store_true", help="use the bundled diagnostic problems")
    p.add_argument("--problems", type=int, default=3, help="number of coach-authored problems (without --pack)")
    p.add_argument("--topics", help="comma-separated topic ids, one per coach-authored problem")
    p = sub.add_parser("drill", parents=[common], help="single-problem timed drill (bundled, recommended, or --topic)")
    p.add_argument("--topic", choices=TOPIC_IDS)
    p.add_argument("--pack", metavar="ID", help="bundled problem id")
    p.add_argument("--minutes", type=int, default=25)
    for name, help_text in (("test", "run main.py on the samples (a pass is recorded as SAMPLE_AC, not solved)"),
                            ("stress", "fuzz main.py against the hidden oracle (its AC is the final verdict)")):
        p = sub.add_parser(name, parents=[common], help=help_text)
        p.add_argument("--problem", help="problem folder or id (default: the session's only problem)")
        p.add_argument("--no-record", action="store_true", help="do not write to the ledger")
        p.add_argument("--tl", type=float, help="time limit in seconds")
        p.add_argument("--ml", type=int, help="memory limit in MiB")
        if name == "stress":
            p.add_argument("--rounds", type=int, default=ROUNDS)
            p.add_argument("--seeds", help="comma-separated generator seeds (overrides --rounds)")
    p = sub.add_parser("verify", parents=[common], help="coach-only: check an authored problem with its reference solution")
    p.add_argument("folder", nargs="?", help="problem folder (same as --problem)")
    p.add_argument("--problem", help="problem folder (same as the positional argument)")
    p.add_argument("--rounds", type=int, default=ROUNDS)
    p.add_argument("--seeds")
    p.add_argument("--tl", type=float)
    p.add_argument("--ml", type=int)
    p = sub.add_parser("hint", parents=[common], help="request the next hint tier (logged as dirt)")
    p.add_argument("problem", nargs="?")
    p.add_argument("--tier", type=int, choices=sorted(TIER_NAMES), help="replay a tier (default: the next unserved tier)")
    sub.add_parser("start", parents=[common], help="start the clock of a session with coach-authored problems")
    sub.add_parser("status", parents=[common], help="clock, per-problem progress, penalty")
    sub.add_parser("report", parents=[common], help="Markdown readiness report")
    return parser


def main(argv: list[str]) -> int:
    args = _parser().parse_args(argv)
    root = _root(args)
    ledger = Ledger(root.state)
    try:
        return {"init-contest": cmd_init_contest, "drill": cmd_drill, "test": cmd_test, "stress": cmd_stress,
                "verify": cmd_verify, "start": cmd_start, "hint": cmd_hint, "status": cmd_status, "report": cmd_report}[args.command](args, root, ledger)
    except JudgeError as error:
        print(f"coach: {error}", file=sys.stderr)
        return 2
