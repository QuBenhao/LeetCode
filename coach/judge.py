"""Local ACM/ICPC judge: sample runs, stress fuzzing, ICPC verdicts, Python-ACM trap tagging."""

from __future__ import annotations

import importlib.util
import json
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from coach.config import HIDDEN_DIR, PACKAGE_DIR, SOLUTION_FILE

PENALTY_PER_FAIL = 20  # ICPC minutes of dirt per failed submission
DEFAULT_TL = 2.0
DEFAULT_ML_MB = 256

TRAP_LABELS = {
    "recursion_re": "deep recursion -> RE",
    "slow_io_tle": "slow I/O -> TLE",
    "dirty_state_wa": "dirty multi-case state -> WA",
    "formatting_wa": "output formatting -> WA",
}


class JudgeError(Exception):
    """Raised when the problem workspace is not ready to be judged."""


@dataclass
class RunResult:
    rc: int | None
    wall: float
    rss: int
    stdout: bytes
    stderr: str
    timed_out: bool


@dataclass
class CaseResult:
    name: str
    verdict: str  # AC, WA, TLE, RE, MLE
    trap: str | None
    wall: float
    rss: int
    counterexample: bytes | None = None  # the input only; never the expected output
    detail: str = ""


@dataclass
class StressReport:
    ok: bool
    failure: CaseResult | None
    rows: list  # (seed, tier, label, verdict, wall, rss)
    oracle_error: str | None = None


def run_program(script: Path, data: bytes, cwd: Path, tl: float, ml: int, *args: str) -> RunResult:
    """Run ``script`` with ``data`` on stdin and measure wall time and peak RSS."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        inp, out, report = tmp / "in", tmp / "out", tmp / "report.json"
        inp.write_bytes(data)
        subprocess.run(
            [sys.executable, "-m", "coach.probe", str(report), str(inp), str(out),
             str(tl), str(ml), str(Path(cwd).resolve()), str(Path(script).resolve()), *args],
            cwd=PACKAGE_DIR.parent, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
        )
        result = json.loads(report.read_text(encoding="utf-8"))
        stdout = out.read_bytes()
    return RunResult(result["rc"], result["wall"], result["rss"], stdout, result["stderr"], result["timed_out"])


def load_meta(problem_dir: Path) -> dict:
    meta_file = problem_dir / HIDDEN_DIR / "meta.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8")) if meta_file.exists() else {}
    meta.setdefault("tl", DEFAULT_TL)
    meta.setdefault("ml_mb", DEFAULT_ML_MB)
    meta.setdefault("multi_case", True)
    meta.setdefault("strict_output", True)
    return meta


def compare(expected: bytes, actual: bytes, strict: bool = True) -> tuple[str, str | None]:
    """Whitespace-insensitive like a real checker; strict mode also requires the same tokens per line."""
    if expected.split() != actual.split():
        return "WA", None
    if strict and _line_tokens(expected) != _line_tokens(actual):
        return "WA", "formatting_wa"
    return "AC", None


def _line_tokens(data: bytes) -> list[list[bytes]]:
    lines = data.replace(b"\r\n", b"\n").split(b"\n")
    while lines and not lines[-1].split():
        lines.pop()
    return [line.split() for line in lines]


def judge_run(run: RunResult, expected: bytes, tl: float, ml: int, strict: bool = True) -> tuple[str, str | None]:
    if run.timed_out or run.wall > tl:
        return "TLE", None
    if "MemoryError" in run.stderr or run.rss > ml:
        return "MLE", None
    if run.rc != 0:
        if "RecursionError" in run.stderr or run.rc == -signal.SIGSEGV:
            return "RE", "recursion_re"
        return "RE", None
    return compare(expected, run.stdout, strict)


def trap_for(verdict: str, trap: str | None, source: str, multi_case_input: bool) -> str | None:
    """Tag the Python-ACM trap that most plausibly explains a failed case."""
    if verdict == "WA":
        if trap == "formatting_wa":
            return trap
        return "dirty_state_wa" if multi_case_input else None
    if verdict == "TLE":
        return None if "sys.stdin.buffer" in source else "slow_io_tle"
    return trap


def seed_tier(seed: int) -> tuple[str, int]:
    """Generator convention: seed % 5 -> 1 tiny, 2 medium, 3 max, otherwise killer k.

    Killer seeds come in pairs (4,5), (9,10), (14,15), ... for k = 0, 1, 2, ...
    """
    rest = seed % 5
    if rest == 1:
        return "tiny", 0
    if rest == 2:
        return "medium", 0
    if rest == 3:
        return "max", 0
    return "killer", (seed - 4 - (rest == 0)) // 5


def default_seeds(n_killers: int, rounds: int) -> list[int]:
    """Two seeds per regular tier, then one seed per declared killer, then more variants."""
    core = [1, 6, 2, 7, 3, 8]  # all tiny, then medium, then max seeds
    killers = [4 + 5 * k for k in range(max(n_killers, 1))]
    variants = [s for s in range(1, 5 * max(n_killers, 1) + 9) if s not in core and s not in killers]
    plan = core + killers + variants
    while len(plan) < rounds:
        plan.append(plan[-1] + 1)
    return plan[:rounds]


def format_counterexample(data: bytes, max_lines: int = 40, max_bytes: int = 4000) -> str:
    text = data.decode("utf-8", "replace").rstrip("\n")
    lines = text.split("\n")
    shown, size = [], 0
    for line in lines:
        if len(shown) >= max_lines or size + len(line) > max_bytes:
            shown.append(f"... ({len(lines) - len(shown)} more lines)")
            break
        shown.append(line)
        size += len(line)
    return "\n".join(shown)


def _require(*paths: Path) -> None:
    for path in paths:
        if not path.exists():
            raise JudgeError(f"missing {path}")


def _last_error(stderr: str) -> str:
    lines = [ln for ln in stderr.strip().split("\n") if ln.strip()]
    return lines[-1][:200] if lines else ""


def run_samples(problem_dir: Path, tl: float | None = None, ml_mb: int | None = None, script: Path | None = None) -> list[CaseResult]:
    meta = load_meta(problem_dir)
    tl = tl or meta["tl"]
    ml = (ml_mb or meta["ml_mb"]) << 20
    script = script or problem_dir / SOLUTION_FILE
    _require(script)
    samples = sorted((problem_dir / "samples").glob("*.in"))
    if not samples:
        raise JudgeError(f"no samples in {problem_dir / 'samples'}")
    results = []
    for idx, inp in enumerate(samples, 1):
        ans = inp.with_suffix(".ans")
        _require(ans)
        data = inp.read_bytes()
        run = run_program(script, data, problem_dir, tl, ml)
        verdict, trap = judge_run(run, ans.read_bytes(), tl, ml, meta["strict_output"])
        results.append(CaseResult(f"sample {idx}", verdict, trap, run.wall, run.rss,
                                  data if verdict != "AC" else None, _last_error(run.stderr)))
    return results


def _gen_info(gen: Path) -> list[str]:
    try:
        spec = importlib.util.spec_from_file_location("coach_gen", gen)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return list(getattr(module, "KILLERS", []))
    except Exception:  # the generator is still runnable; only the label is lost
        return []


def stress(problem_dir: Path, seeds=None, tl: float | None = None, ml_mb: int | None = None, shrink_budget: int = 40, script: Path | None = None, rounds: int = 10) -> StressReport:
    """Fuzz a solution against the hidden oracle. Stops at the first failing seed (smallest tier first)."""
    meta = load_meta(problem_dir)
    tl = tl or meta["tl"]
    ml = (ml_mb or meta["ml_mb"]) << 20
    hidden = problem_dir / HIDDEN_DIR
    gen, oracle, script = hidden / "gen.py", hidden / "oracle.py", script or problem_dir / SOLUTION_FILE
    _require(gen, oracle, script)
    source = script.read_text(encoding="utf-8", errors="replace")
    killers = _gen_info(gen)
    seeds = list(seeds) if seeds else default_seeds(len(killers), rounds)
    harness_tl = max(tl * 5, 15.0)  # generator and oracle are not the contestant's problem
    rows = []
    for seed in seeds:
        tier, index = seed_tier(seed)
        label = f"killer: {killers[index % len(killers)]}" if tier == "killer" and killers else tier
        made = run_program(gen, b"", hidden, harness_tl, ml, str(seed))
        if made.timed_out or made.rc != 0:
            raise JudgeError(f"gen.py failed on seed {seed}: {_last_error(made.stderr)}")
        data = made.stdout
        expected = run_program(oracle, data, hidden, harness_tl, ml)
        if expected.timed_out or expected.rc != 0:
            return StressReport(False, None, rows, f"oracle.py failed on seed {seed}: {_last_error(expected.stderr)}")
        run = run_program(script, data, problem_dir, tl, ml)
        verdict, trap = judge_run(run, expected.stdout, tl, ml, meta["strict_output"])
        trap = trap_for(verdict, trap, source, meta["multi_case"] and _case_count(data) > 1)
        rows.append((seed, tier, label, verdict, run.wall, run.rss))
        if verdict != "AC":
            if verdict == "WA" and trap != "formatting_wa":
                data = _shrink(script, oracle, data, problem_dir, hidden, expected.stdout, tl, ml, meta["strict_output"], shrink_budget)
            return StressReport(False, CaseResult(f"seed {seed} ({label})", verdict, trap, run.wall, run.rss, data, _last_error(run.stderr)), rows)
    return StressReport(True, None, rows)


def _case_count(data: bytes) -> int:
    try:
        return int(data.split(None, 1)[0])
    except (ValueError, IndexError):
        return 1


def _shrink(script, oracle, data, problem_dir, hidden, expected, tl, ml, strict, budget) -> bytes:
    """Line-level delta debugging: drop lines while the solution keeps failing with WA."""
    lines = data.split(b"\n")
    if len(lines) > budget:
        return data
    i = 0
    while i < len(lines) and budget > 0:
        candidate = b"\n".join(lines[:i] + lines[i + 1:])
        budget -= 1
        reference = run_program(oracle, candidate, hidden, tl, ml)
        if reference.timed_out or reference.rc != 0:
            i += 1
            continue
        run = run_program(script, candidate, problem_dir, tl, ml)
        if judge_run(run, reference.stdout, tl, ml, strict)[0] == "WA":
            lines = lines[:i] + lines[i + 1:]
        else:
            i += 1
    return b"\n".join(lines)


def tier_summary(rows) -> dict:
    """Per-tier worst wall time / RSS, exposing sum(n) scaling and killer regressions."""
    summary = {}
    for _, tier, _, _, wall, rss in rows:
        best = summary.setdefault(tier, {"wall": 0.0, "rss": 0})
        best["wall"] = max(best["wall"], wall)
        best["rss"] = max(best["rss"], rss)
    return summary
