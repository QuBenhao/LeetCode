"""Workspace scaffolding: the contestant's main.py and the coach-authored problem files."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from coach.config import HIDDEN_DIR, SOLUTION_FILE

MAIN_PY = '''import sys


def solve(data):
    """`data` is the whole stdin as bytes; return a list of output lines."""
    it = iter(data.split())
    t = int(next(it))
    out = []
    for _ in range(t):
        n = int(next(it))
        a = [int(next(it)) for _ in range(n)]
        # your solution here
    return out


def main():
    data = sys.stdin.buffer.read()
    sys.stdout.write("\\n".join(map(str, solve(data))) + "\\n")


if __name__ == "__main__":
    main()
'''

GEN_PY = '''"""Hidden test generator. Usage: python3 gen.py SEED  -> one test input on stdout.

Tier convention used by `coach stress` (seed % 5):
    1 -> tiny (brute-force range), 2 -> medium, 3 -> max single case,
    4 or 0 -> killer k, where the killer seeds are the pairs (4,5), (9,10), (14,15), ...
    for k = 0, 1, 2, ... taken from KILLERS below. The default plan runs one seed per killer.
For multi-case problems keep the total size of all cases within the sum(n) bound.
Killer tiers must include the traps the problem invites, e.g. "many cases (sum n)",
"adversarial values" (anti-hash multiples of 2**61 - 1), "recursion chain".
"""
import random
import sys

KILLERS = ["many cases (sum n)", "adversarial values", "recursion chain"]


def main(seed: int) -> str:
    rnd = random.Random(seed)
    cases = []
    # build `cases`: a list of strings, each ending with "\\n"
    return f"{len(cases)}\\n" + "".join(cases)


if __name__ == "__main__":
    sys.stdout.write(main(int(sys.argv[1])))
'''

ORACLE_PY = '''"""Hidden brute-force reference. Reads stdin, writes stdout. Must be obviously correct."""
import sys


def main():
    data = sys.stdin.buffer.read()
    raise NotImplementedError("coach: implement the brute-force oracle")


if __name__ == "__main__":
    main()
'''

SOL_PY = '''"""Hidden intended solution (fast). Used for `coach verify` and tier-3 minimal-diff hints."""
import sys


def main():
    data = sys.stdin.buffer.read()
    raise NotImplementedError("coach: implement the intended solution")


if __name__ == "__main__":
    main()
'''

STATEMENT_MD = """# {pid}. {title}

_Contestant-facing. Never name the technique, algorithm or data structure the problem needs._

## Statement

(One to three short paragraphs. Define every term before using it.)

## Input

(Strict format: the first line holds the number of test cases `t`, then `t` cases follow.
Describe every token and every line, in order.)

## Output

(Strict format: one line per test case, exact tokens and order.)

## Constraints

- `1 <= t <= 10^4`
- (size bounds, plus the guarantee that the total size over all cases is bounded)

## Samples

See `samples/`. Add at least three: a trivial one, an edge case, and one with maximal values.
"""

HINTS_JSON = {"1": "", "2": "", "3": ""}


def new_problem(dest: Path, pid: str, title: str, topics: list[str], minutes: int = 25) -> None:
    """Create a coach-authored problem skeleton plus the contestant's main.py."""
    hidden = dest / HIDDEN_DIR
    hidden.mkdir(parents=True, exist_ok=False)
    (dest / "samples").mkdir()
    (dest / SOLUTION_FILE).write_text(MAIN_PY, encoding="utf-8")
    (dest / "statement.md").write_text(STATEMENT_MD.format(pid=pid, title=title), encoding="utf-8")
    (hidden / "gen.py").write_text(GEN_PY, encoding="utf-8")
    (hidden / "oracle.py").write_text(ORACLE_PY, encoding="utf-8")
    (hidden / "sol.py").write_text(SOL_PY, encoding="utf-8")
    (hidden / "hints.json").write_text(json.dumps(HINTS_JSON, indent=1) + "\n", encoding="utf-8")
    (hidden / "meta.json").write_text(json.dumps({
        "id": pid, "title": title, "topics": topics, "tl": 2.0, "ml_mb": 256, "multi_case": True,
        "strict_output": True, "minutes": minutes, "spoiler": ""}, indent=1) + "\n", encoding="utf-8")


def copy_pack(src: Path, dest: Path) -> None:
    """Copy a bundled problem into a workspace; the reference solution stays hidden in the pack."""
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(SOLUTION_FILE, "sol.py", "__pycache__"))
    (dest / SOLUTION_FILE).write_text(MAIN_PY, encoding="utf-8")
