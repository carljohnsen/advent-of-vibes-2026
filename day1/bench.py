#!/usr/bin/env python3
"""Benchmark part1.py / part2.py on input.txt: wall clock and memory.

Reports three things per part:
  * end-to-end CLI wall clock (median of RUNS subprocess launches, includes
    Python interpreter start-up),
  * peak resident set size of those child processes,
  * compute-only wall clock and Python-allocated peak for solve(), i.e. the
    algorithm without any process start-up.
"""

import statistics
import subprocess
import sys
import time
import tracemalloc
from resource import RUSAGE_CHILDREN, getrusage
from types import ModuleType

import part1
import part2

HERE = __file__.rsplit("/", 1)[0]
INPUT = f"{HERE}/input.txt"
RUNS = 50
PARTS: list[ModuleType] = [part1, part2]


def child_peak_kb() -> int:
    """Peak RSS in KiB of every child process waited on so far."""
    return getrusage(RUSAGE_CHILDREN).ru_maxrss


def measure_cli(module: ModuleType) -> tuple[float, float, float, int]:
    """Median/min/max wall ms over RUNS CLI launches, plus child peak RSS."""
    script = f"{HERE}/{module.__name__}.py"
    times, peak = [], 0
    for _ in range(RUNS):
        before = time.perf_counter()
        subprocess.run([sys.executable, script, INPUT], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        times.append((time.perf_counter() - before) * 1000)
        peak = max(peak, child_peak_kb())
    return (statistics.median(times), min(times), max(times), peak)


def measure_compute(module: ModuleType, text: str) -> tuple[float, int]:
    """Median ms of solve(text) over 200 runs, and peak Python allocation of one run."""
    times = []
    for _ in range(200):
        start = time.perf_counter()
        module.solve(text)
        times.append((time.perf_counter() - start) * 1000)
    tracemalloc.start()
    module.solve(text)
    peak_bytes = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return statistics.median(times), peak_bytes


if __name__ == "__main__":
    try:
        with open(INPUT, encoding="utf-8") as handle:
            text = handle.read()
    except OSError as error:
        sys.exit(f"bench: cannot read input: {error}")

    print(f"input: {INPUT} ({len(text)} bytes, {len(text.split())} IDs); CLI runs={RUNS}")
    for module in PARTS:
        median, fastest, slowest, peak_kb = measure_cli(module)
        compute_ms, peak_bytes = measure_compute(module, text)
        print(f"{module.__name__}: cli median {median:.2f} ms "
              f"(min {fastest:.2f}, max {slowest:.2f}) | peak RSS {peak_kb} KiB "
              f"({peak_kb / 1024:.1f} MiB) | solve() {compute_ms:.3f} ms "
              f"| solve() peak alloc {peak_bytes / 1024:.1f} KiB")
