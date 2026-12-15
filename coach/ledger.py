"""Append-only event ledger (``coach/state.json``) and the contest clock."""

from __future__ import annotations

import fcntl
import json
import os
import tempfile
import time
from collections import Counter
from pathlib import Path

HALF_LIFE_DAYS = 14
SAMPLE_AC = "SAMPLE_AC"  # samples passed; the problem is solved only once `coach stress` passes
# Penalty dirt (minutes) per hint tier, counted once per served tier before the problem's first AC.
HINT_DIRT = {1: 0, 2: 5, 3: 5}


class Ledger:
    """Events are only ever appended; the file is rewritten atomically after each append."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.lock = self.path.with_name(self.path.name + ".lock")
        self.events: list[dict] = []
        self._reload()

    def _reload(self) -> None:
        self.events = []
        if self.path.exists():
            try:
                self.events = list(json.loads(self.path.read_text(encoding="utf-8")).get("events", []))
            except (ValueError, OSError):
                self.events = []

    def append(self, event: dict) -> dict:
        """Read-modify-write under an exclusive lock, so overlapping processes never drop events."""
        event = dict(event)
        event["ts"] = round(time.time(), 3)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.lock, "a", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self._reload()  # another writer may have appended since this instance was created
            self.events.append(event)
            self._flush()
        return event

    def _flush(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=".state-", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump({"version": 1, "events": self.events}, handle, indent=1)
            os.replace(tmp, self.path)
        except BaseException:  # never leave a half-written temp file behind
            Path(tmp).unlink(missing_ok=True)
            raise

    def active_session(self) -> dict | None:
        """The latest session start. Its clock anchors are those of `coach start` when the
        session was created with a pending clock (coach-authored problems)."""
        for index in range(len(self.events) - 1, -1, -1):
            event = self.events[index]
            if event["type"] != "session_start":
                continue
            if event.get("clock") != "pending":
                return event
            session = dict(event)
            for later in self.events[index + 1:]:
                if later["type"] == "clock_start" and later.get("session") == event["name"]:
                    session.update(wall=later["wall"], mono=later["mono"], clock="running")
            return session
        return None

    def of_session(self, name: str | None) -> list[dict]:
        return [e for e in self.events if e.get("session") == name]


def clock_pair() -> tuple[float, float]:
    return time.time(), time.monotonic()


def elapsed_minutes(session: dict) -> float:
    """Minutes since the session started.

    The monotonic anchor is used while it stays consistent with the wall clock; after a
    reboot or sleep (monotonic pauses, walls do not) the wall clock keeps the contest
    clock running, as a real ICPC clock would. A pending clock has not started yet.
    """
    if session.get("clock") == "pending":
        return 0.0
    wall, mono = clock_pair()
    mono_elapsed = mono - session["mono"]
    wall_elapsed = wall - session["wall"]
    if abs(wall_elapsed - mono_elapsed) > 5:
        return max(0.0, wall_elapsed) / 60
    return max(0.0, mono_elapsed) / 60


def clock_text(minutes: float) -> str:
    seconds = int(minutes * 60)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def final_verdict(event: dict) -> str:
    """Verdict as far as solved status is concerned: a sample pass never solves a problem.

    Ledgers written before sample passes were labelled `SAMPLE_AC` stored them as `AC`.
    """
    verdict = event["verdict"]
    return SAMPLE_AC if verdict == "AC" and event.get("mode") == "test" else verdict


def session_summary(events: list[dict]) -> dict:
    """Per-problem progress for one session: AC time, dirt, submission tally."""
    problems: dict[str, dict] = {}
    for event in events:
        if event["type"] not in ("submission", "hint"):
            continue
        pid = event["problem"]
        state = problems.setdefault(pid, {"ac_min": None, "dirt": 0, "fails": 0, "hints": 0, "verdicts": Counter()})
        if event["type"] == "hint":
            if state["ac_min"] is None:
                state["hints"] += 1
                state["dirt"] += HINT_DIRT.get(event["tier"], 0)
            continue
        verdict = final_verdict(event)
        state["verdicts"][verdict] += 1
        if state["ac_min"] is None:
            if verdict == "AC":
                state["ac_min"] = event["elapsed_min"]
            elif verdict != SAMPLE_AC:
                state["fails"] += 1
                state["dirt"] += event["penalty"]
    return problems


def progress_text(state: dict) -> str:
    """One line of per-problem progress: the AC time, or the verdict tally so far."""
    if state["ac_min"] is not None:
        return f"AC at {state['ac_min']:.0f} min"
    labels = {SAMPLE_AC: "samples passed"}
    return ", ".join(f"{labels.get(k, k)} x{v}" for k, v in state["verdicts"].most_common()) or "opened"
