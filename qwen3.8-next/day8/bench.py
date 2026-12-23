"""Wall-clock and memory measurements for both parts on a real input.

``tracemalloc`` reserves enough arena space to inflate the process's own peak
RSS (~316 MiB on CPython 3.12), so this reports the *heap* the solutions use
and leaves peak RSS to an out-of-process measurement (``/usr/bin/time -v``).

Run ``python3 bench.py [input]`` from this folder.
"""

from __future__ import annotations

import sys
import time
import tracemalloc
from collections.abc import Callable
from pathlib import Path

from day08 import parse, solve1, solve2

Solver = Callable[[str, int, int], str]
REPEATS = 200


def measure(solve: Solver, seed: str, start: int, length: int) -> tuple[float, int]:
    """Best of ``REPEATS`` runs: seconds per run, plus peak heap bytes so far."""
    best = float("inf")
    for _ in range(REPEATS):
        began = time.perf_counter()
        solve(seed, start, length)
        best = min(best, time.perf_counter() - began)
    return best, tracemalloc.get_traced_memory()[1]


def main() -> int:
    """Time and weigh both parts on ``input``."""
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "input.txt")
    seed, start, length = parse(path.read_text())
    tracemalloc.start()
    results: list[tuple[str, str, float, int]] = []
    for name, solve in (("part 1", solve1), ("part 2", solve2)):
        answer = solve(seed, start, length)
        results.append((name, answer, *measure(solve, seed, start, length)))
    tracemalloc.stop()
    for name, answer, seconds, peak in results:
        print(
            f"{name}: {answer}  best of {REPEATS}: {seconds * 1e6:.1f} us"
            f"  peak heap: {peak / 1024:.1f} KiB"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
