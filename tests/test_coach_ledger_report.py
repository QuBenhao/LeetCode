"""Ledger, contest clock and readiness scoring tests (stdlib unittest only)."""

import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

import coach.report as coach_report
from coach.judge import PENALTY_PER_FAIL
from coach.ledger import HINT_DIRT, Ledger, SAMPLE_AC, clock_text, elapsed_minutes, session_summary
from coach.report import analyze, next_drill_command, pack_ids, render_markdown
from coach.topics import TOPIC_IDS

DAY = 86400


def sub(verdict, minute, topics=("dp",), trap=None, session="s", problem="p", ts=None):
    return {"type": "submission", "session": session, "problem": problem, "topics": list(topics), "verdict": verdict,
            "trap": trap, "penalty": 0 if verdict == "AC" else PENALTY_PER_FAIL, "elapsed_min": minute, "ts": ts or time.time()}


def hint(tier, minute, problem="p", session="s"):
    return {"type": "hint", "session": session, "problem": problem, "tier": tier, "topics": ["dp"], "elapsed_min": minute, "ts": time.time()}


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = Path(self._tmp.name) / "coach" / "state.json"

    def test_append_persists_and_survives_reload(self):
        ledger = Ledger(self.path)
        first = ledger.append({"type": "session_start", "name": "c1"})
        ledger.append({"type": "submission", "session": "c1", "problem": "p", "verdict": "WA"})
        reloaded = Ledger(self.path)
        self.assertEqual([e["type"] for e in reloaded.events], ["session_start", "submission"])
        self.assertIn("ts", first)
        self.assertEqual(json.loads(self.path.read_text())["events"][1]["verdict"], "WA")
        reloaded.append({"type": "submission", "session": "c1", "problem": "p", "verdict": "AC"})
        self.assertEqual(len(Ledger(self.path).events), 3)  # append-only: earlier events are kept verbatim

    def test_failed_flush_leaves_no_temp_file_behind(self):
        ledger = Ledger(self.path)
        with mock.patch("coach.ledger.os.replace", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                ledger.append({"type": "session_start", "name": "c1"})
        self.assertEqual(list(self.path.parent.glob(".state-*")), [])
        self.assertFalse(self.path.exists())
        ledger.append({"type": "session_start", "name": "c1"})  # the lock was released: writing still works
        self.assertEqual(len(Ledger(self.path).events), 1)

    def test_corrupt_or_missing_state_starts_empty(self):
        self.assertEqual(Ledger(self.path).events, [])
        self.path.parent.mkdir(parents=True)
        self.path.write_text("{not json")
        self.assertEqual(Ledger(self.path).events, [])
        Ledger(self.path).append({"type": "x"})
        self.assertEqual(len(Ledger(self.path).events), 1)

    def test_overlapping_processes_keep_every_event(self):
        # Every writer holds its read-modify-write window open for 0.2 s, so the processes overlap unless serialized.
        writer = (
            "import sys, time\nfrom pathlib import Path\nfrom coach.ledger import Ledger\n"
            "class SlowLedger(Ledger):\n"
            "    def _reload(self):\n        super()._reload()\n        time.sleep(0.2)\n"
            "SlowLedger(Path(sys.argv[1])).append({'type': 'submission', 'writer': int(sys.argv[2])})\n"
        )
        env = dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[1]))
        writers = [subprocess.Popen([sys.executable, "-c", writer, str(self.path), str(i)], env=env,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE) for i in range(5)]
        for proc in writers:
            _, err = proc.communicate(timeout=60)
            self.assertEqual(proc.returncode, 0, err.decode())
        self.assertEqual(sorted(e["writer"] for e in Ledger(self.path).events), list(range(5)))

    def test_active_session_is_the_latest_start(self):
        ledger = Ledger(self.path)
        self.assertIsNone(ledger.active_session())
        ledger.append({"type": "session_start", "name": "old"})
        ledger.append({"type": "submission", "session": "old", "problem": "p", "verdict": "WA"})
        ledger.append({"type": "session_start", "name": "new"})
        self.assertEqual(ledger.active_session()["name"], "new")
        self.assertEqual(len(ledger.of_session("old")), 1)  # the start event itself carries "name"


class ClockTests(unittest.TestCase):
    def test_monotonic_anchor_while_consistent_with_wall_clock(self):
        wall, mono = time.time(), time.monotonic()
        session = {"wall": wall - 600, "mono": mono - 600}
        self.assertAlmostEqual(elapsed_minutes(session), 10.0, delta=0.1)

    def test_wall_clock_takes_over_after_reboot_or_sleep(self):
        wall, mono = time.time(), time.monotonic()
        session = {"wall": wall - 3600, "mono": mono - 5}  # monotonic clock paused for an hour
        self.assertAlmostEqual(elapsed_minutes(session), 60.0, delta=0.1)

    def test_clock_text(self):
        self.assertEqual(clock_text(0), "00:00")
        self.assertEqual(clock_text(66 + 48.5 / 60), "66:48")


class AnalysisTests(unittest.TestCase):
    def test_empty_ledger(self):
        a = analyze([])
        self.assertEqual((a["score"], a["attempted"], a["dirt_rate"], a["penalty"]), (0, 0, 0.0, 0))
        self.assertEqual(a["next_drill"], ("pack", "diag_a"))
        self.assertEqual(a["first_ac"], [])

    def test_clean_ac_today_scores_full_weight_in_its_buckets(self):
        now = time.time()
        a = analyze([sub("AC", 12, ("dp", "trees"), ts=now)], now)
        self.assertEqual(a["buckets"]["dp"], {"weight": 1.0, "solved": 1, "mastery": 50})
        self.assertEqual(a["buckets"]["trees"]["mastery"], 50)
        self.assertEqual(a["buckets"]["dp"]["mastery"], 50)
        self.assertEqual(a["first_ac"], [12])
        self.assertEqual((a["dirt_rate"], a["penalty"], a["score"]), (0.0, 0, 8))  # 2 of 12 buckets at 50

    def test_mastery_halves_every_14_days(self):
        now = time.time()
        fresh = analyze([sub("AC", 5, ts=now)], now)["buckets"]["dp"]
        old = analyze([sub("AC", 5, ts=now - 14 * DAY)], now)["buckets"]["dp"]
        self.assertEqual(old["weight"], 0.5)
        self.assertEqual(old["mastery"], 29)

    def test_failed_submissions_and_hints_are_dirt_before_ac_only(self):
        events = [sub("WA", 3, trap="dirty_state_wa"), sub("TLE", 7, trap="slow_io_tle"), hint(1, 8), hint(2, 9),
                  sub("AC", 15), sub("WA", 40)]
        a = analyze(events)
        self.assertEqual(a["penalty"], 45)  # 2 x 20 + one tier-2 hint (5); tier 1 is free, post-AC is ignored
        self.assertEqual(a["dirt_rate"], 1.0)
        self.assertEqual(a["buckets"]["dp"]["weight"], 0.5)  # a dirty AC counts half
        self.assertEqual(a["traps"], {"dirty_state_wa": 1, "slow_io_tle": 1})
        self.assertEqual(a["score"], 2)  # mastery 29 / 12 buckets = 2.4, x (1 - 0.25)

    def test_unsolved_attempt_counts_as_dirt(self):
        a = analyze([sub("RE", 2, trap="recursion_re"), sub("RE", 5, trap="recursion_re")], )
        self.assertEqual((a["attempted"], a["solved"], a["dirtied"], a["penalty"]), (1, 0, 1, 40))
        self.assertEqual(a["first_ac"], [])

    def test_next_drill_moves_from_pack_to_weakest_topic(self):
        events = []
        for pid in pack_ids():
            events.append(sub("AC", 10, topics=("dp", "graphs_bfs_dfs"), problem=pid, session=pid))
        a = analyze(events)
        self.assertEqual(a["next_drill"][0], "topic")
        weakest = min(TOPIC_IDS, key=lambda t: (a["buckets"][t]["mastery"], TOPIC_IDS.index(t)))
        self.assertEqual(a["next_drill"][1], weakest)
        self.assertEqual(next_drill_command(a), f"python3 -m coach drill --topic {weakest}")
        events.append(sub("AC", 10, topics=("dp",), problem="diag_b", session="diag_b2"))
        self.assertEqual(analyze([e for e in events if e["problem"] != "diag_c"])["next_drill"], ("pack", "diag_c"))

    def test_sample_pass_is_neither_a_solve_nor_dirt(self):
        sample = dict(sub(SAMPLE_AC, 5), mode="test")
        a = analyze([sample, sub("WA", 8), hint(2, 9)])
        self.assertEqual((a["solved"], a["penalty"], a["first_ac"]), (0, 25, []))  # failed stress + tier-2 hint
        events = [sample, sub("WA", 8), dict(sub("AC", 12), mode="stress")]
        a = analyze(events)
        self.assertEqual((a["solved"], a["penalty"], a["first_ac"]), (1, 20, [12]))
        state = session_summary(events)["p"]
        self.assertEqual((state["ac_min"], state["fails"], state["dirt"], state["verdicts"]), (12, 1, 20, {"SAMPLE_AC": 1, "WA": 1, "AC": 1}))
        self.assertIn("| s | p | AC (dirty) | 12 | +20 |", render_markdown(events, {"name": "s", "kind": "drill", "minutes": 25}))

    def test_legacy_sample_pass_stored_as_ac_is_not_a_solve(self):
        legacy = dict(sub("AC", 5), mode="test")
        self.assertEqual(analyze([legacy, sub("WA", 9)])["solved"], 0)
        self.assertIsNone(session_summary([legacy])["p"]["ac_min"])
        self.assertEqual(session_summary([legacy])["p"]["verdicts"], {"SAMPLE_AC": 1})

    def test_pending_clock_has_no_elapsed_time(self):
        session = {"wall": time.time() - 3600, "mono": time.monotonic() - 3600, "clock": "pending"}
        self.assertEqual(elapsed_minutes(session), 0.0)

    def test_markdown_report_lists_every_section(self):
        session = {"name": "s", "kind": "contest", "minutes": 90}
        events = [sub("WA", 3, trap="recursion_re"), sub("AC", 15), hint(1, 4)]
        text = render_markdown(events, session, elapsed_min=20.5)
        for needle in ("14-Day Contest Readiness Score", "Next Recommended Drill", "| Bucket | Mastery |",
                       "Dirt Rate: **100%**", "Penalty dirt: **+20 min**", "First-AC Latency",
                       "deep recursion -> RE", "| s | p | AC (dirty) | 15 | +20 |", "| p | AC at 15 min | +20 |",
                       "69:30 remaining"):
            self.assertIn(needle, text)
        self.assertEqual(len([line for line in text.split("\n") if line.startswith("| ") and " | " in line and line.count("|") == 5]) >= len(TOPIC_IDS), True)

    def test_session_summary(self):
        events = [sub("WA", 3), sub("WA", 5), hint(3, 7), sub("AC", 9), hint(1, 30)]  # the last hint is after the AC
        state = session_summary(events)["p"]
        self.assertEqual((state["ac_min"], state["fails"], state["dirt"]), (9, 2, 2 * PENALTY_PER_FAIL + 5))
        self.assertEqual(state["verdicts"], {"WA": 2, "AC": 1})

    def test_hint_dirt_is_five_per_paid_tier_and_free_on_replay(self):
        self.assertEqual(HINT_DIRT, {1: 0, 2: 5, 3: 5})
        self.assertIs(coach_report.HINT_DIRT, HINT_DIRT)  # re-exported, not a second copy
        # a sample pass, a failed stress run, tiers 1..3, the AC, then a hint after it (the CLI never logs a replay)
        events = [dict(sub(SAMPLE_AC, 2), mode="test"), sub("WA", 4), hint(1, 5), hint(2, 6), hint(3, 7),
                  sub("AC", 9), hint(1, 12)]
        a = analyze(events)
        self.assertEqual((a["penalty"], a["dirtied"]), (PENALTY_PER_FAIL + 10, 1))  # tiers 1..3 cost 0 + 5 + 5
        state = session_summary(events)["p"]
        self.assertEqual((state["ac_min"], state["fails"], state["hints"], state["dirt"]), (9, 1, 3, PENALTY_PER_FAIL + 10))
        text = render_markdown(events, {"name": "s", "kind": "drill", "minutes": 25})
        self.assertIn("(+20 per failed submission, +5 per tier-2 or tier-3 hint)", text)
        self.assertIn("| s | p | AC (dirty) | 9 | +30 |", text)  # analyze(): the Attempts table
        self.assertIn("| p | AC at 9 min | +30 |", text)  # session_summary(): the Current Session table


if __name__ == "__main__":
    unittest.main()
