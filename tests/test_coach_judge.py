"""Judge unit tests: every ICPC verdict, trap tagging, stress fuzzing, shrinking (stdlib unittest only)."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from coach.judge import (JudgeError, compare, default_seeds, run_samples, seed_tier,
                         stress, tier_summary)

SUM_FAST_IO = """import sys
it = iter(sys.stdin.buffer.read().split())
out = []
for _ in range(int(next(it))):
    out.append(sum(int(next(it)) for _ in range(int(next(it)))))
sys.stdout.write("\\n".join(map(str, out)) + "\\n")
"""
SUM_SLOW_IO = """import sys
out = []
for _ in range(int(sys.stdin.readline())):
    n = int(sys.stdin.readline())
    out.append(sum(map(int, sys.stdin.readline().split())))
sys.stdout.write("\\n".join(map(str, out)) + "\\n")
"""
SUM_WRONG = SUM_FAST_IO.replace("out.append(sum(", "out.append(1 + sum(")
ONE_TOKEN_PER_LINE = SUM_FAST_IO.replace('"\\n".join(map(str, out))', "' '.join(map(str, out))")
SUM_ORACLE = "import sys\nit = iter(sys.stdin.buffer.read().split()); t = int(next(it))\n" \
             "sys.stdout.write('\\n'.join(str(sum(int(next(it)) for _ in range(int(next(it))))) for _ in range(t)) + '\\n')\n"
SUM_GEN = """import sys
KILLERS = ["many cases"]
def main(seed):
    if seed % 5 == 1:
        return "2\\n2\\n1 2\\n3\\n3 4 5\\n"
    return "3\\n1\\n5\\n1\\n6\\n1\\n7\\n"
sys.stdout.write(main(int(sys.argv[1])))
"""


class Problem:
    """Minimal ACM workspace builder for tests."""

    def __init__(self, root, main, samples, gen=None, oracle=SUM_ORACLE, meta=None):
        self.dir = Path(root)
        hidden = self.dir / "_coach"
        hidden.mkdir(parents=True)
        (self.dir / "samples").mkdir()
        (self.dir / "main.py").write_text(main)
        if gen:
            (hidden / "gen.py").write_text(gen)
            (hidden / "oracle.py").write_text(oracle)
        data = {"tl": 2.0, "ml_mb": 256, "multi_case": True, "strict_output": True, "topics": ["dp"]}
        data.update(meta or {})
        (hidden / "meta.json").write_text(__import__("json").dumps(data))
        for i, (text, answer) in enumerate(samples, 1):
            (self.dir / "samples" / f"{i}.in").write_text(text)
            (self.dir / "samples" / f"{i}.ans").write_text(answer)


class JudgeVerdictTests(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = self._tmp.name
        self.samples = [("1\n2\n3 4\n", "7\n"), ("1\n3\n1 1 1\n", "3\n")]

    def problem(self, main, **kwargs):
        return Problem(Path(self.root) / kwargs.pop("name", "p"), main, kwargs.pop("samples", self.samples), **kwargs).dir

    def test_ac_on_samples_with_fast_io_and_slow_io(self):
        for i, source in enumerate((SUM_FAST_IO, SUM_SLOW_IO)):
            results = run_samples(self.problem(source, name=f"p{i}"))
            self.assertEqual([r.verdict for r in results], ["AC", "AC"], source)
        self.assertIsNone(results[0].trap)
        self.assertGreater(results[0].rss, 0)

    def test_wa_shows_only_the_counterexample_input(self):
        results = run_samples(self.problem(SUM_WRONG))
        self.assertEqual(results[0].verdict, "WA")
        self.assertEqual(results[0].counterexample, b"1\n2\n3 4\n")
        self.assertNotIn(b"7", results[0].counterexample)  # the expected answer is never disclosed

    def test_tle(self):
        slow = "import time\ntime.sleep(3)\n"
        results = run_samples(self.problem(slow), tl=0.5)
        self.assertEqual(results[0].verdict, "TLE")
        self.assertGreaterEqual(results[0].wall, 0.5)

    def test_re_and_recursion_trap(self):
        results = run_samples(self.problem("1/0\n"))
        self.assertEqual((results[0].verdict, results[0].trap), ("RE", None))
        self.assertIn("ZeroDivisionError", results[0].detail)
        deep = "def f(n):\n    return f(n + 1)\nf(0)\n"
        results = run_samples(self.problem(deep, name="deep"))
        self.assertEqual((results[0].verdict, results[0].trap), ("RE", "recursion_re"))

    def test_mle(self):
        hungry = "x = bytearray(300 << 20)\nprint(len(x))\n"
        results = run_samples(self.problem(hungry), ml_mb=128)
        self.assertEqual(results[0].verdict, "MLE")
        self.assertGreater(results[0].rss, 128 << 20)

    def test_formatting_wa_trap(self):
        problem = self.problem(ONE_TOKEN_PER_LINE, samples=[("2\n3\n1 2 3\n2\n4 5\n", "6\n9\n")])
        results = run_samples(problem)
        self.assertEqual((results[0].verdict, results[0].trap), ("WA", "formatting_wa"))
        self.assertEqual(compare(b"1 2\n3\n", b"1\n2 3\n"), ("WA", "formatting_wa"))
        self.assertEqual(compare(b"1 2\n3\n", b"1  2 \r\n3"), ("AC", None))

    def test_missing_files_raise_judge_error(self):
        with self.assertRaises(JudgeError):
            run_samples(Path(self.root) / "nowhere")


class JudgeStressTests(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def test_correct_solution_passes_every_tier(self):
        problem = Problem(self.root / "ok", SUM_FAST_IO, [("1\n2\n1 2\n", "3\n")], SUM_GEN)
        report = stress(problem.dir, [1, 2, 3, 4])
        self.assertTrue(report.ok, report.failure)
        self.assertEqual([r[3] for r in report.rows], ["AC"] * 4)
        self.assertEqual(set(tier_summary(report.rows)), {"tiny", "medium", "max", "killer"})

    def test_dirty_multi_case_state_is_caught_and_tagged(self):
        dirty = ("import sys\nit = iter(sys.stdin.buffer.read().split()); t = int(next(it)); total = 0\n"
                 "for _ in range(t):\n    for _ in range(int(next(it))):\n        total += int(next(it))\n"
                 "    print(total)\n")
        problem = Problem(self.root / "dirty", dirty, [("1\n2\n1 2\n", "3\n")], SUM_GEN)
        self.assertEqual(run_samples(problem.dir)[0].verdict, "AC")  # single-case samples pass
        report = stress(problem.dir, [1])
        self.assertFalse(report.ok)
        self.assertEqual((report.failure.verdict, report.failure.trap), ("WA", "dirty_state_wa"))

    def test_stress_finds_and_shrinks_a_counterexample(self):
        gen = 'import sys\nKILLERS = ["x"]\nsys.stdout.write("1 2\\n2 4\\n5 6\\n6 8\\n7 8\\n" if int(sys.argv[1]) % 2 else "2 4\\n")\n'
        oracle = ("import sys\nout = []\nfor line in sys.stdin.buffer.read().split(b'\\n'):\n"
                  "    if line.strip():\n        a, b = map(int, line.split()); out.append(str(a + b))\n"
                  "sys.stdout.write('\\n'.join(out) + '\\n')\n")
        wrong = oracle.replace("out.append(str(a + b))", "out.append(str(a * b if a % 2 == 0 and b % 2 == 0 else a + b))")
        problem = Problem(self.root / "shrink", wrong, [("1\n2\n1 2\n", "3\n")], gen, oracle, {"multi_case": False})
        report = stress(problem.dir, [1])
        self.assertEqual(report.failure.verdict, "WA")
        # minimal: every passing line was removed; one failing line remains (either of them)
        self.assertIn(report.failure.counterexample, (b"2 4\n", b"6 8\n", b"2 4", b"6 8"))
        self.assertIsNone(report.failure.trap)

    def test_slow_io_tle_is_tagged(self):
        slow = "import time\ntime.sleep(3)\n"
        problem = Problem(self.root / "slowio", slow, [("1\n1\n1\n", "1\n")], SUM_GEN)
        report = stress(problem.dir, [1], tl=0.5)
        self.assertEqual((report.failure.verdict, report.failure.trap), ("TLE", "slow_io_tle"))
        fast = "import sys\nimport time\nsys.stdin.buffer.read(); time.sleep(3)\n"
        problem.dir.joinpath("main.py").write_text(fast)
        report = stress(problem.dir, [1], tl=0.5)
        self.assertEqual((report.failure.verdict, report.failure.trap), ("TLE", None))

    def test_oracle_failure_is_reported(self):
        problem = Problem(self.root / "badoracle", SUM_FAST_IO, [("1\n1\n1\n", "1\n")], SUM_GEN, "1/0\n")
        report = stress(problem.dir, [1])
        self.assertFalse(report.ok)
        self.assertIn("oracle.py failed", report.oracle_error)

    def test_default_seeds_cover_every_killer(self):
        plan = default_seeds(4, 10)
        killers = [seed_tier(s)[1] for s in plan if seed_tier(s)[0] == "killer"]
        self.assertEqual(killers, [0, 1, 2, 3])
        tiers = [seed_tier(s)[0] for s in plan]
        self.assertEqual(tiers.index("max") < tiers.index("killer"), True)  # smallest tiers run first
        self.assertEqual(len(default_seeds(3, 10)), 10)
        self.assertEqual(seed_tier(5), ("killer", 0))
        self.assertEqual(seed_tier(10), ("killer", 1))


if __name__ == "__main__":
    sys.exit(unittest.main())
