"""Measure wall clock and peak memory for both parts on the real input.

Timing and allocation are profiled in separate passes: ``tracemalloc`` records
a traceback for every allocation, which slows tuple-heavy code several-fold, so
leaving it on during the timed runs would report the profiler, not the solver.
"""

import pathlib
import resource
import statistics
import subprocess
import sys
import time
import tracemalloc

from squares import Map, count_aligned, count_any, trees_from

RUNS = 30
SOURCE = pathlib.Path(__file__).parent


def time_once(counter, trees: Map) -> float:
    """Seconds spent counting squares in ``trees``."""
    start = time.perf_counter()
    counter(trees)
    return time.perf_counter() - start


def peak_heap(counter, trees: Map) -> int:
    """Bytes of Python heap the counter touches at its widest."""
    tracemalloc.start()
    counter(trees)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


def profile(name: str, counter, text: str) -> None:
    """Report timing (untraced) then heap high-water (traced) for one counter."""
    trees = trees_from(text)
    runs = [time_once(counter, trees) for _ in range(RUNS)]
    print(
        f"{name:20} best {min(runs) * 1000:6.2f} ms   "
        f"mean {statistics.mean(runs) * 1000:6.2f} ms   "
        f"peak heap {peak_heap(counter, trees) / 1024:5.1f} KiB"
    )


def report_process(script: str) -> None:
    """Time a bare ``python3 script`` run and report its peak resident set."""
    before = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    start = time.perf_counter()
    subprocess.run(
        [sys.executable, script], check=True, cwd=SOURCE, stdout=subprocess.DEVNULL
    )
    elapsed = (time.perf_counter() - start) * 1000
    after = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    print(
        f"{script + ' end to end':20} {elapsed:6.2f} ms   "
        f"peak rss {max(after, before) / 1024:5.1f} MiB"
    )


def main() -> None:
    """Benchmark both parts and their end-to-end process costs."""
    text = (SOURCE / "input.txt").read_text()
    profile("part 1 count_aligned", count_aligned, text)
    profile("part 2 count_any", count_any, text)
    for script in ("part1.py", "part2.py"):
        report_process(script)


if __name__ == "__main__":
    main()
