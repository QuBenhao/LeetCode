"""Child-process runner.

Usage (from the judge): ``python -m coach.probe <report> <input> <output> <tl> <ml> <cwd> <script>``

The judge spawns this helper so that ``RUSAGE_CHILDREN`` covers exactly one
solution process, giving an accurate peak RSS per run on macOS and Linux.
"""

import json
import os
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path


def _cpu_limit(seconds: float):
    def apply():
        cpu = int(seconds) + 2
        resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu + 1))

    return apply


def run(script: Path, input_file: Path, output_file: Path, cwd: Path, tl: float, ml: int, args: list[str]) -> dict:
    with open(input_file, "rb") as stdin, open(output_file, "wb") as stdout:
        started = time.monotonic()
        proc = subprocess.Popen(
            [sys.executable, str(script), *args],
            stdin=stdin,
            stdout=stdout,
            stderr=subprocess.PIPE,
            cwd=str(cwd),
            start_new_session=True,
            preexec_fn=_cpu_limit(tl),
        )
        timed_out = False
        try:
            _, stderr = proc.communicate(timeout=tl + 0.5)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            _, stderr = proc.communicate()
        wall = time.monotonic() - started
    maxrss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    rss_bytes = maxrss if sys.platform == "darwin" else maxrss * 1024
    return {
        "rc": proc.returncode if not timed_out else None,
        "wall": wall,
        "rss": rss_bytes,
        "stderr": stderr.decode("utf-8", "replace")[-4096:],
        "timed_out": timed_out,
    }


def main(argv: list[str]) -> int:
    report, input_file, output_file, tl, ml, cwd, script, *args = argv
    result = run(Path(script), Path(input_file), Path(output_file), Path(cwd), float(tl), int(ml), args)
    Path(report).write_text(json.dumps(result), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
