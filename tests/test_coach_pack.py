"""Starter diagnostic pack: no spoilers, reference/oracle agreement, killer calibration, CLI flow."""

import contextlib
import importlib.util
import io
import json
import random
import re
import shutil
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from coach.cli import main
from coach.config import HIDDEN_DIR, PACK_DIR, SOLUTION_FILE
from coach.judge import default_seeds, load_meta, run_program, run_samples, stress
from coach.report import pack_ids
from coach.topics import TOPIC_IDS

PACKS = ["diag_a", "diag_b", "diag_c"]
SPOILERS = ("prefix", "hash", "deque", "monotonic", "binary search", "bisect", "bfs", "dfs", "dynamic programming",
            "two pointers", "greedy", "algorithm", "complexity", "o(n", "modulo 1", "recursion", "data structure")

DICT_SOLUTION = """import sys
from collections import defaultdict
seen = defaultdict(int)
it = iter(sys.stdin.buffer.read().split())
out = []
for _ in range(int(next(it))):
    n, k = int(next(it)), int(next(it))
    acc = ans = 0
    for _ in range(n):
        acc += int(next(it))
        ans += seen[acc - k]
        seen[acc] += 1
    out.append(ans)
sys.stdout.write("\\n".join(map(str, out)) + "\\n")
"""

RECURSIVE_LANDING = """import sys
from collections import deque
def landing(g, n, m, i):
    r, c = divmod(i, m)
    if g[r][c] == 62:
        j = i + 1 if c + 1 < m and g[r][c + 1] != 35 else None
    elif g[r][c] == 118:
        j = i + m if r + 1 < n and g[r + 1][c] != 35 else None
    else:
        return i
    return i if j is None else landing(g, n, m, j)
it = iter(sys.stdin.buffer.read().split())
out = []
for _ in range(int(next(it))):
    n, m = int(next(it)), int(next(it))
    g = [next(it) for _ in range(n)]
    dist = {-1: 0}
    s = next(r * m + c for r in range(n) for c in range(m) if g[r][c] == 83)
    e = next(r * m + c for r in range(n) for c in range(m) if g[r][c] == 69)
    dist[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        r, c = divmod(u, m)
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= rr < n and 0 <= cc < m and g[rr][cc] != 35:
                w = landing(g, n, m, rr * m + cc)
                if w not in dist:
                    dist[w] = dist[u] + 1
                    q.append(w)
    out.append(str(dist.get(e, -1)))
sys.stdout.write("\\n".join(out) + "\\n")
"""


SINGLE_COLUMN = "6\n2 1\nS\nE\n3 1\nS\n#\nE\n3 1\nS\nv\nE\n4 1\nS\n.\nv\nE\n3 1\nE\n.\nS\n1 3\nS.E\n"
SINGLE_COLUMN_ANSWER = b"1 1\n-1 0\n1 1\n2 1\n2 1\n2 1\n"


QUADRATIC_SOLUTION = """import sys
it = iter(sys.stdin.buffer.read().split())
out = []
for _ in range(int(next(it))):
    n, k = int(next(it)), int(next(it))
    a = [int(next(it)) for _ in range(n)]
    ans = 0
    for i in range(n):
        acc = 0
        for x in a[i:]:
            acc += x
            ans += acc == k
    out.append(ans)
sys.stdout.write("\\n".join(map(str, out)) + "\\n")
"""


def pack(pid):
    return PACK_DIR / pid


class PackContentTests(unittest.TestCase):
    def test_three_bundled_problems(self):
        self.assertEqual(pack_ids(), PACKS)

    def test_statements_hide_every_topic_tag(self):
        for pid in PACKS:
            text = (pack(pid) / "statement.md").read_text(encoding="utf-8").lower()
            for word in SPOILERS:
                self.assertNotIn(word, text, f"{pid} statement leaks '{word}'")
            self.assertNotIn("_coach", text)

    def test_meta_topics_and_three_hint_tiers(self):
        for pid in PACKS:
            meta = load_meta(pack(pid))
            self.assertTrue(meta["topics"], pid)
            self.assertTrue(set(meta["topics"]) <= set(TOPIC_IDS), pid)
            hints = json.loads((pack(pid) / HIDDEN_DIR / "hints.json").read_text(encoding="utf-8"))
            self.assertEqual(sorted(hints), ["1", "2", "3"], pid)
            self.assertTrue(all(hints[t].strip() for t in hints), pid)
            for name in ("gen.py", "oracle.py", "sol.py"):
                self.assertTrue((pack(pid) / HIDDEN_DIR / name).is_file(), f"{pid}/{name}")

    def test_default_plan_covers_each_declared_killer(self):
        from coach.judge import seed_tier
        for pid in PACKS:
            spec = importlib.util.spec_from_file_location("coach_gen", pack(pid) / HIDDEN_DIR / "gen.py")
            gen = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(gen)
            plan = default_seeds(len(gen.KILLERS), 10)
            hit = {seed_tier(s)[1] for s in plan if seed_tier(s)[0] == "killer"}
            self.assertEqual(hit, set(range(len(gen.KILLERS))), pid)
            self.assertGreaterEqual(len(gen.KILLERS), 3, pid)


class PackReferenceTests(unittest.TestCase):
    """Reference solutions pass the samples and agree with the oracle on the default fuzz plan."""

    def test_oracle_reproduces_every_sample_answer(self):
        from coach.judge import run_program
        for pid in PACKS:
            for sample in sorted((pack(pid) / "samples").glob("*.in")):
                run = run_program(pack(pid) / HIDDEN_DIR / "oracle.py", sample.read_bytes(), pack(pid), 30, 512 << 20)
                self.assertEqual(run.rc, 0, (pid, sample.name, run.stderr[-300:]))
                self.assertEqual(run.stdout.split(), sample.with_suffix(".ans").read_bytes().split(), (pid, sample.name))

    def test_reference_solution_passes_samples_and_stress(self):
        for pid in PACKS:
            verdicts = [c.verdict for c in run_samples(pack(pid), script=pack(pid) / HIDDEN_DIR / "sol.py")]
            self.assertEqual(verdicts, ["AC"] * len(verdicts), pid)
            report = stress(pack(pid), script=pack(pid) / HIDDEN_DIR / "sol.py")
            self.assertTrue(report.ok, (pid, report.failure, report.oracle_error))
            self.assertGreaterEqual(len(report.rows), 9, pid)

    def test_anti_hash_killer_breaks_a_dict_solution_but_not_random_max(self):
        gen, problem = pack("diag_a") / HIDDEN_DIR / "gen.py", pack("diag_a")
        self.assertEqual(stress(problem, [3], script=pack("diag_a") / HIDDEN_DIR / "oracle.py").ok, True)
        with TemporaryDirectory() as tmp:
            work = Path(tmp) / "w"
            shutil.copytree(problem, work, ignore=shutil.ignore_patterns("sol.py"))
            (work / SOLUTION_FILE).write_text(DICT_SOLUTION)
            self.assertTrue(stress(work, [3]).ok)  # the hash table is fine on ordinary data
            report = stress(work, [4], shrink_budget=0)
            self.assertEqual((report.failure.verdict, report.failure.trap), ("TLE", None))

    def test_recursion_chain_killer_breaks_a_recursive_landing_function(self):
        with TemporaryDirectory() as tmp:
            work = Path(tmp) / "w"
            shutil.copytree(pack("diag_c"), work, ignore=shutil.ignore_patterns("sol.py"))
            (work / SOLUTION_FILE).write_text(RECURSIVE_LANDING)
            report = stress(work, [4])
            self.assertEqual((report.failure.verdict, report.failure.trap), ("RE", "recursion_re"))


class SingleColumnTests(unittest.TestCase):
    """A field with one column (m == 1) allows only vertical moves."""

    def outputs(self, data):
        runs = {name: run_program(pack("diag_c") / HIDDEN_DIR / name, data, pack("diag_c"), 10, 256 << 20)
                for name in ("sol.py", "oracle.py")}
        for name, run in runs.items():
            self.assertEqual(run.rc, 0, (name, run.stderr[-300:]))
        return {name: run.stdout.split() for name, run in runs.items()}

    def test_reachable_blocked_and_conveyor_columns(self):
        out = self.outputs(SINGLE_COLUMN.encode())
        self.assertEqual(out["sol.py"], SINGLE_COLUMN_ANSWER.split())
        self.assertEqual(out["sol.py"], out["oracle.py"])

    def test_random_single_column_fields_agree_with_the_oracle(self):
        rnd = random.Random(0)
        fields = []
        for n in [rnd.randint(2, 9) for _ in range(30)] + [50] * 3:  # small: oracle brute force; long: oracle BFS
            s, e = rnd.sample(range(n), 2)
            rows = ["#" if rnd.random() < 0.3 else rnd.choice(".>v") for _ in range(n)]
            rows[s], rows[e] = "S", "E"
            fields.append(f"{n} 1\n" + "\n".join(rows) + "\n")
        out = self.outputs((f"{len(fields)}\n" + "".join(fields)).encode())
        self.assertEqual(out["sol.py"], out["oracle.py"])
        self.assertEqual(len(out["sol.py"]), 2 * len(fields))

    def test_diag_c_generator_reserves_two_endpoints_for_every_seed(self):
        spec = importlib.util.spec_from_file_location("coach_gen_c", pack("diag_c") / HIDDEN_DIR / "gen.py")
        gen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gen)
        single_column = set()
        for seed in range(102):  # 0..100 plus 101, a small-field tier seed that used to crash
            lines = gen.main(seed).splitlines()
            i = 1
            for _ in range(int(lines[0])):
                n, m = map(int, lines[i].split())
                rows = lines[i + 1:i + 1 + n]
                i += 1 + n
                self.assertGreaterEqual(n * m, 2, seed)
                self.assertEqual(len(rows), n, seed)
                self.assertTrue(all(len(row) == m for row in rows), seed)
                self.assertEqual(sum(row.count("S") for row in rows), 1, seed)
                self.assertEqual(sum(row.count("E") for row in rows), 1, seed)
                start = next((r, row.index("S")) for r, row in enumerate(rows) if "S" in row)
                end = next((r, row.index("E")) for r, row in enumerate(rows) if "E" in row)
                self.assertNotEqual(start, end, seed)
                if m == 1:
                    single_column.add(seed)
        self.assertTrue(single_column, "no single-column field was generated")


class CliFlowTests(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    @staticmethod
    def handed_over(out):
        return Path(next(line for line in out.splitlines() if line.startswith("Problem: "))[len("Problem: "):])

    def coach(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try:
                code = main(["--root", str(self.root), *args])
            except SystemExit as exit:  # argparse rejects bad choices with exit code 2
                code = exit.code
        return code, out.getvalue()

    def test_day1_diagnostic_flow(self):
        code, out = self.coach("init-contest", "day1", "--pack")
        self.assertEqual(code, 0, out)
        self.assertIn("90 min", out)
        self.assertNotIn("prefix", out.lower())
        for pid in PACKS:
            problem = self.root / "workspace" / "day1" / pid
            self.assertIn("sys.stdin.buffer", (problem / SOLUTION_FILE).read_text())
            self.assertFalse((problem / HIDDEN_DIR / "sol.py").exists())  # reference stays in the pack
            self.assertTrue((problem / HIDDEN_DIR / "oracle.py").exists())
        state = json.loads((self.root / "state.json").read_text())
        self.assertEqual([e["type"] for e in state["events"]], ["session_start"])
        self.assertIn('"mono"', (self.root / "state.json").read_text())

        problem = self.root / "workspace" / "day1" / "diag_a"
        (problem / SOLUTION_FILE).write_text("print(0)\n")
        code, out = self.coach("test", "--problem", "diag_a")
        self.assertEqual(code, 1)
        self.assertIn("Verdict: WA   penalty +20", out)
        shutil.copy(pack("diag_a") / HIDDEN_DIR / "sol.py", problem / SOLUTION_FILE)
        code, out = self.coach("test", "--problem", "diag_a")
        self.assertEqual((code, "Verdict: SAMPLE_AC" in out), (0, True))
        code, out = self.coach("status")  # passing the samples is progress, not a solve
        self.assertIn("samples passed x1", out)
        self.assertNotIn("AC at", out)
        self.assertIn("| diag_a | WA x1, samples passed x1 | +20 |", self.coach("report")[1])
        code, out = self.coach("stress", "--problem", "diag_a", "--seeds", "1")
        self.assertEqual((code, "Verdict: AC" in out), (0, True))
        events = json.loads((self.root / "state.json").read_text())["events"]
        self.assertEqual([(e["verdict"], e["penalty"]) for e in events if e["type"] == "submission"],
                         [("WA", 20), ("SAMPLE_AC", 0), ("AC", 0)])
        self.assertTrue(all(e["elapsed_min"] >= 0 for e in events if e["type"] == "submission"))

        code, out = self.coach("status")
        self.assertIn("Session: day1", out)
        self.assertIn("dirt +20", out)
        self.assertIn("AC at 0 min", out)
        self.assertIn("remaining", out)
        code, out = self.coach("report")
        self.assertIn("14-Day Contest Readiness Score", out)
        self.assertIn("Solved: 1 / 1 attempted", out)
        self.assertIn("| day1 | diag_a | AC (dirty) |", out)
        self.assertIn("## Current Session", out)
        self.assertIn("| diag_a | AC at 0 min | +20 |", out)

    def test_sample_pass_then_stress_failure_is_not_a_solve(self):
        code, out = self.coach("drill", "--pack", "diag_a")
        problem = self.handed_over(out)
        (problem / SOLUTION_FILE).write_text(QUADRATIC_SOLUTION)  # right on the samples, too slow on a maximal case
        self.assertEqual(self.coach("test")[0], 0)
        code, out = self.coach("stress", "--seeds", "3")
        self.assertEqual(code, 1)
        self.assertIn("Verdict: TLE   penalty +20", out)
        code, out = self.coach("status")
        self.assertNotIn("AC at", out)
        self.assertIn("TLE x1", out)
        self.assertIn("dirt +20", out)
        code, out = self.coach("report")
        self.assertIn("Solved: 0 / 1 attempted", out)
        self.assertIn("| diag_a | unsolved | - | +20 |", out)
        self.assertNotIn("First-AC Latency", out)

        shutil.copy(pack("diag_a") / HIDDEN_DIR / "sol.py", problem / SOLUTION_FILE)
        code, out = self.coach("stress", "--seeds", "3")
        self.assertEqual((code, "Verdict: AC" in out), (0, True))
        code, out = self.coach("report")
        self.assertIn("Solved: 1 / 1 attempted", out)
        self.assertIn("| diag_a | AC (dirty) |", out)
        self.assertIn("| diag_a | AC at 0 min | +20 |", out)
        self.assertEqual(self.coach("stress", "--seeds", "3", "--no-record")[0], 0)
        submissions = [e["verdict"] for e in json.loads((self.root / "state.json").read_text())["events"] if e["type"] == "submission"]
        self.assertEqual(submissions, ["SAMPLE_AC", "TLE", "AC"])

    def test_verify_accepts_positional_and_flag_and_gates_on_samples(self):
        for argv in (("verify", str(pack("diag_c"))), ("verify", "--problem", str(pack("diag_c")))):
            code, out = self.coach(*argv, "--seeds", "1")
            self.assertEqual((code, out.startswith("samples sample 1")), (0, True), out)
            self.assertIn("OK: reference solution passes the samples and matches the oracle", out)
        with TemporaryDirectory() as tmp:
            broken = Path(tmp) / "diag_c"
            shutil.copytree(pack("diag_c"), broken, ignore=shutil.ignore_patterns("__pycache__"))
            (broken / "samples" / "2.ans").write_text("1 1\n0 0\n")  # a wrong sample answer
            code, out = self.coach("verify", "--problem", str(broken), "--seeds", "1")
            self.assertEqual(code, 1)
            self.assertIn("samples sample 2               WA", out)
            self.assertIn("sample 2: reference solution got WA", out)
            self.assertNotIn("OK", out)
        self.assertEqual(self.coach("verify")[0], 2)
        self.assertEqual(self.coach("verify", str(pack("diag_c")), "--problem", str(pack("diag_c")))[0], 2)

    def test_hint_tiers_are_enforced_and_logged(self):
        self.coach("drill", "--pack", "diag_a")
        self.assertEqual(self.coach("hint", "diag_a", "--tier", "3")[0], 2)  # locked
        self.assertEqual(self.coach("hint", "diag_a", "--tier", "2")[0], 2)
        code, out = self.coach("hint", "diag_a")
        self.assertEqual(code, 0)
        self.assertIn("(invariant question)", out)
        self.assertNotIn("Dirt", out)
        code, out = self.coach("hint", "diag_a", "--tier", "2")
        self.assertIn("Dirt +5 min", out)
        self.assertNotIn("sol.py", out)  # tier 2 is a keyword, not the diff
        code, out = self.coach("hint", "diag_a", "--tier", "3")
        self.assertIn("Dirt +5 min", out)
        tiers = [e["tier"] for e in json.loads((self.root / "state.json").read_text())["events"] if e["type"] == "hint"]
        self.assertEqual(tiers, [1, 2, 3])
        self.assertIn("dirt +10", self.coach("status")[1])

    def test_hint_replay_and_post_ac_hint_are_free(self):
        def hints():
            return [e["tier"] for e in json.loads((self.root / "state.json").read_text())["events"] if e["type"] == "hint"]

        problem = self.handed_over(self.coach("drill", "--pack", "diag_a")[1])
        self.coach("hint", "diag_a")
        code, out = self.coach("hint", "diag_a", "--tier", "1")  # a replay of a served tier
        self.assertEqual((code, "Hint tier 1" in out, "Dirt" in out), (0, True, False))
        self.assertEqual(hints(), [1])  # no duplicate ledger append
        shutil.copy(pack("diag_a") / HIDDEN_DIR / "sol.py", problem / SOLUTION_FILE)
        self.coach("stress", "--seeds", "1")
        self.assertIn("AC at 0 min", self.coach("status")[1])
        code, out = self.coach("hint", "diag_a")  # tier 2, first served after the AC: logged, not charged
        self.assertEqual((code, "Hint tier 2" in out, "Dirt" in out), (0, True, False))
        self.assertEqual(hints(), [1, 2])
        self.assertRegex(self.coach("status")[1], r"AC at 0 min\s+dirt \+0")
        self.assertIn("| AC at 0 min | +0 |", self.coach("report")[1])
        (problem / SOLUTION_FILE).write_text("print(0)\n")
        self.coach("test")  # a failed submission after the AC is logged, but it is not dirt
        status = self.coach("status")[1]
        self.assertRegex(status, r"AC at 0 min\s+dirt \+0")
        self.assertIn("penalty +0 min", status)  # `coach status` applies the rules of `coach report`

        (self.root / "state.json").write_text(json.dumps({"version": 1, "events": []}))  # no active session
        code, out = self.coach("hint", str(pack("diag_a")), "--tier", "1")
        self.assertEqual((code, "Hint tier 1" in out, "Dirt" in out), (0, True, False))
        self.assertEqual(hints(), [])  # nothing is logged or charged without a session

    def test_a_problem_outside_the_active_session_is_judged_as_sessionless(self):
        def session_events(name):
            return [(e["type"], e.get("verdict", e.get("tier"))) for e in json.loads((self.root / "state.json").read_text())["events"]
                    if e.get("session", e.get("name")) == name]

        self.coach("init-contest", "diagnostic", "--pack")
        earlier = self.root / "workspace" / "diagnostic" / "diag_a"
        shutil.copy(pack("diag_a") / HIDDEN_DIR / "sol.py", earlier / SOLUTION_FILE)
        self.coach("stress", "--problem", "diag_a", "--seeds", "1")
        self.coach("init-contest", "diagnostic2", "--pack")  # this is now the active session
        outside = self.root / "outside" / "diag_a"  # not in any workspace
        shutil.copytree(earlier, outside)
        for folder in (earlier, outside):
            code, out = self.coach("stress", "--problem", str(folder), "--seeds", "1")
            self.assertEqual((code, "Verdict: AC" in out), (0, True), folder)  # still judged ...
            self.coach("test", "--problem", str(folder))
            code, out = self.coach("hint", str(folder))
            self.assertEqual((code, "Dirt" in out), (0, False), folder)  # ... but credited to no session
        self.assertEqual(session_events("diagnostic2"), [("session_start", None)])
        self.assertEqual(session_events("diagnostic"), [("session_start", None), ("submission", "AC")])
        status = self.coach("status")[1]
        self.assertIn("Session: diagnostic2", status)
        self.assertNotIn("  diag_a", status)  # no per-problem row: nothing of the outside runs reached this session
        self.assertNotIn("AC at", status)

        for _ in range(2):  # the session's own problem pays for its tier-2 hint as usual
            self.coach("hint", "diag_a")
        self.assertEqual(session_events("diagnostic2"), [("session_start", None), ("hint", 1), ("hint", 2)])
        self.assertRegex(self.coach("status")[1], r"diag_a\s+opened\s+dirt \+5")

    def test_hint_without_tier_advances_one_tier_per_call(self):
        self.coach("drill", "--pack", "diag_a")
        served = [self.coach("hint", "diag_a")[1] for _ in range(3)]
        self.assertEqual([re.search(r"Hint tier (\d)", out).group(1) for out in served], ["1", "2", "3"])
        self.assertEqual(["Dirt +5" in served[1], "Dirt +5" in served[2]], [True, True])  # tier 2 and tier 3 cost +5 each
        status = self.coach("status")[1]
        self.assertIn("dirt +10", status)
        self.assertIn("penalty +10 min", status)  # the same penalty `coach report` computes, paid hints included
        code, out = self.coach("hint", "diag_a")
        self.assertEqual(code, 2)
        self.assertIn("All 3 hint tiers for 'diag_a' were served", out)
        self.assertNotIn("Hint tier", out)
        replay = self.coach("hint", "diag_a", "--tier", "2")  # explicit replay still works
        self.assertEqual((replay[0], "Hint tier 2" in replay[1], "Dirt" in replay[1]), (0, True, False))
        self.assertEqual(self.coach("hint", "diag_a", "--tier", "9")[1], "")  # argparse: no such tier (exit 2)
        tiers = [e["tier"] for e in json.loads((self.root / "state.json").read_text())["events"] if e["type"] == "hint"]
        self.assertEqual(tiers, [1, 2, 3])  # the replay and the exhausted request add no dirt

    def test_drill_recommendations_and_agent_scaffold(self):
        code, out = self.coach("drill")
        self.assertEqual(code, 0, out)
        self.assertIn("Problem:", out)
        self.assertIn("/diag_a", out)  # empty ledger: the first bundled problem is recommended
        self.assertNotIn("Coach: author", out)
        self.assertIn("never open _coach/", out)

        code, out = self.coach("drill", "--topic", "binary_search")
        self.assertEqual(code, 0, out)
        self.assertNotIn("binary_search", out)  # the topic is coach-only
        self.assertNotIn("binary search", out.lower())
        printed = next(line for line in out.splitlines() if line.startswith("Problem: "))
        scaffold = Path(printed[len("Problem: "):]) / HIDDEN_DIR
        self.assertNotIn("binary_search", str(scaffold))  # the folder name is shown to the contestant
        self.assertEqual(json.loads((scaffold / "meta.json").read_text())["topics"], ["binary_search"])
        self.assertIn("sys.stdin.buffer", (scaffold.parent / SOLUTION_FILE).read_text())
        self.assertIn("coach verify", out)
        self.assertIn("coach start", out)  # authored: the clock waits for the handover

        self.assertEqual(self.coach("drill", "--topic", "nope")[0], 2)
        self.assertEqual(self.coach("test", "--problem", "diag_a")[0], 2)  # bundled ids need `drill --pack`

    def test_duplicate_names_and_missing_session(self):
        self.assertEqual(self.coach("status")[1].splitlines()[0], "No active session.")
        self.assertEqual(self.coach("test")[0], 2)
        self.coach("init-contest", "mock", "--pack")
        code, out = self.coach("init-contest", "mock", "--pack")
        self.assertIn("Session 'mock-2'", out)
        code, out = self.coach("test", "--problem", "diag_b")  # several problems: explicit --problem works
        self.assertEqual(code, 1)
        self.assertIn("WA", out)
        code, out = self.coach("stress", "--problem", "diag_b", "--seeds", "1", "--no-record")
        self.assertEqual(code, 1)
        # two session starts + the recorded `test` submission; the --no-record stress run added nothing
        self.assertEqual(len(json.loads((self.root / "state.json").read_text())["events"]), 3)

    def test_authored_sessions_wait_for_start_bundled_ones_do_not(self):
        code, out = self.coach("init-contest", "mock", "--problems", "1")
        self.assertIn("coach start", out)
        problem = self.root / "workspace" / "mock" / "A"
        (problem / "samples" / "1.in").write_text("1\n1 0\n5\n")
        (problem / "samples" / "1.ans").write_text("0\n")
        (problem / SOLUTION_FILE).write_text("import sys\nsys.stdout.write('0\\n')\n")  # a submission during prep
        self.coach("test", "--problem", "A")
        state = json.loads((self.root / "state.json").read_text())
        self.assertEqual(state["events"][-1]["elapsed_min"], 0.0)  # not timed yet
        state["events"][0]["wall"] -= 3600  # an hour of authoring before the handover
        state["events"][0]["mono"] -= 3600
        (self.root / "state.json").write_text(json.dumps(state))
        code, out = self.coach("status")
        self.assertIn("clock starts with `python3 -m coach start` (90 min)", out)
        self.assertNotIn("elapsed", out)
        self.assertIn("clock not started (`python3 -m coach start`)", self.coach("report")[1])
        self.coach("drill", "--topic", "dp")  # an authored drill waits too ...
        self.assertIn("coach start", self.coach("status")[1])
        self.coach("drill", "--pack", "diag_a")  # ... while a bundled one starts at once
        self.assertIn("remaining", self.coach("status")[1])
        self.assertNotIn("coach start", self.coach("status")[1])

        self.coach("init-contest", "final", "--problems", "1")
        for name in ("1.in", "1.ans"):  # the authored sample, ready for the handover
            shutil.copy(self.root / "workspace" / "mock" / "A" / "samples" / name, self.root / "workspace" / "final" / "A" / "samples" / name)
        code, out = self.coach("start")
        self.assertIn("Session 'final': clock started, 90 min on the clock.", out)
        self.assertEqual(code, 0)
        self.assertRegex(self.coach("status")[1], r"00:00 elapsed, (90:00|89:5\d) remaining")  # authoring time is not counted
        self.assertEqual(self.coach("test", "--problem", "A")[0], 1)
        events = json.loads((self.root / "state.json").read_text())["events"]
        self.assertEqual([e["type"] for e in events if e.get("session", e.get("name")) == "final"], ["session_start", "clock_start", "submission"])
        self.assertIn("already has a running clock", self.coach("start")[1])  # never reset
        self.assertEqual(len([e for e in json.loads((self.root / "state.json").read_text())["events"] if e["type"] == "clock_start"]), 1)
        (self.root / "state.json").write_text(json.dumps({"version": 1, "events": []}))
        self.assertEqual(self.coach("start")[0], 2)

    def test_no_third_party_imports_and_no_network(self):
        for source in sorted((PACK_DIR.parent).glob("*.py")):
            text = source.read_text(encoding="utf-8")
            for banned in ("import requests", "import socket", "urllib", "api_key", "http://", "https://"):
                self.assertNotIn(banned, text, source.name)


if __name__ == "__main__":
    sys.exit(unittest.main())
