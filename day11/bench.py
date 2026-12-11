#!/usr/bin/env python3
"""Wall clock and memory for the Day 11 solutions on the real software."""

import resource
import tracemalloc
from math import inf
from pathlib import Path
from time import perf_counter

import solution1
import solution2
import warehouse

HERE = Path(__file__).resolve().parent
REPEATS = 50


def measure(computation):
    """Best of ``REPEATS`` runs in seconds, then the peak Python heap of one more.

    The heap is measured last and on its own: ``tracemalloc`` records every
    allocation, which slows an allocation-heavy run by an order of magnitude.
    """
    best, answer = inf, None
    for _ in range(REPEATS):
        started = perf_counter()
        answer = computation()
        best = min(best, perf_counter() - started)
    tracemalloc.start()
    answer = computation()
    heap = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return best, heap, answer


def row(name: str, seconds: float, heap: int, answer: object) -> None:
    """Print one measurement line."""
    print(f"{name:>13}  answer {answer:>16,}  {seconds * 1000:8.3f} ms  peak heap {heap / 1024:8.1f} KiB")


def main() -> None:
    """Time both solutions, and size the answer set the naive way would have needed."""
    software = HERE / "input.txt"
    for name, computation in (("solution1", lambda: solution1.location(software)),
                              ("solution2", lambda: solution2.count(software))):
        seconds, heap, answer = measure(computation)
        row(name, seconds, heap, answer)

    program = warehouse.load_program(software)
    span = solution2.locations(program, warehouse.ITEM)
    values = sum(hi - lo + 1 for lo, hi in span)
    print(f"\n{len(program)} instructions, {sum(i.limit is not None for i in program)} guarded")
    print(f"{values:,} location IDs carried as {len(span):,} runs of neighbours")
    print(f"a value-by-value set would have needed about {values * 34 / 10**15:.1f} PB "
          f"({values:,} ints at ~34 B each)")
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(f"peak resident set of this whole benchmark: {peak / 1024:.1f} MiB")


if __name__ == "__main__":
    main()
