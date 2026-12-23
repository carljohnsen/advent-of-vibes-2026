"""Wall clock and memory for the day's solution, measured on the real manual.

    python3 bench.py [repeats]

Stage timings and the heap high-water mark are measured in this process; the
end-to-end numbers come from a fresh interpreter that reports its own peak RSS,
because a process that just ran ``tracemalloc`` for 200 rounds is not
representative of a real run.
"""

from __future__ import annotations

import statistics
import subprocess
import sys
import time
import tracemalloc
from collections.abc import Callable, Sequence
from pathlib import Path

import day06

HERE = Path(__file__).parent

# A fresh child interpreter reads its own peak RSS straight from the kernel, so that
# nothing but the solution itself is measured (no ``resource`` import, no shell).
HWM = """\
def hwm():  # peak resident set in KiB
    with open("/proc/self/status") as status:
        return next(int(line.split()[1]) for line in status if line.startswith("VmHWM"))
"""
BASE = HWM + "print(hwm())\n"
FRESH = (
    HWM
    + """\
import pathlib, sys
sys.path.insert(0, {here!r})
import day06
text = pathlib.Path({input!r}).read_text(encoding="utf-8")
print(day06.solve("part1", text), day06.solve("part2", text))
print(hwm())
"""
)


def fresh(program: str) -> tuple[float, float]:
    """Run ``program`` in a child interpreter; return its wall ms and peak RSS MiB."""
    started = time.perf_counter()
    try:
        child = subprocess.run(
            [sys.executable, "-c", program], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError) as failed:
        raise RuntimeError(f"child interpreter failed: {failed}") from failed
    elapsed = (time.perf_counter() - started) * 1000
    try:
        peak = int(child.stdout.splitlines()[-1]) / 1024
    except (IndexError, ValueError) as unreported:
        raise RuntimeError(
            f"child reported no peak RSS: {child.stdout!r}"
        ) from unreported
    return elapsed, peak


def timed(action: Callable[[], str], repeats: int) -> tuple[list[float], int]:
    """Durations of ``action``, then its heap high-water mark from one separate pass.

    ``tracemalloc`` slows allocation-heavy code several-fold, so it is turned on only
    for the memory pass and never while the clock is running.
    """
    action()  # warm-up: the first call pays for lazy imports and code objects
    durations = []
    for _ in range(repeats):
        started = time.perf_counter()
        action()
        durations.append(time.perf_counter() - started)
    tracemalloc.start()
    action()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return durations, peak


def report(label: str, action: Callable[[], str], repeats: int) -> str:
    """Print one stage's timings; return its answer."""
    durations, peak = timed(action, repeats)
    print(
        f"{label:20} median {statistics.median(durations) * 1000:7.3f} ms"
        f"   min {min(durations) * 1000:7.3f} ms"
        f"   max {max(durations) * 1000:7.3f} ms"
        f"   heap peak {peak / 1024:8.1f} KiB"
    )
    return action()


def repeat_count(argv: Sequence[str]) -> int:
    """The optional repeat count from the command line."""
    try:
        return max(1, int(argv[0])) if argv else 200
    except ValueError as bad:
        raise RuntimeError(f"not a repeat count: {argv[0]!r}") from bad


def main(argv: Sequence[str]) -> int:
    """Benchmark every stage, then a whole run from a cold interpreter."""
    repeats = repeat_count(argv)
    path = HERE / "input.txt"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"cannot read {path}: {error}", file=sys.stderr)
        return 1

    wires = day06.parse_manual(text)
    grid = day06.embed(wires)
    report("parse_manual", lambda: str(len(day06.parse_manual(text))), repeats)
    report(
        "embed + check",
        lambda: str(len(day06.embed(day06.parse_manual(text)))),
        repeats,
    )
    corners = [light for light, links in wires.items() if len(links) == 2]
    report(
        "three BFS walks",
        lambda: str(sum(len(day06.distances(wires, light)) for light in corners[:3])),
        repeats,
    )
    first = report("part1 total", lambda: day06.solve("part1", text), repeats)
    report(
        "part2 after embed",
        lambda: str(day06.place(grid, day06.ANCHORS, day06.QUERY)),
        repeats,
    )
    second = report("part2 total", lambda: day06.solve("part2", text), repeats)

    startup, bare = fresh(BASE)
    program = FRESH.format(here=str(HERE), input=str(path))
    run_ms, peak = fresh(program)
    print(f"\nanswers {first} and {second}")
    print(f"empty interpreter:  {startup:6.1f} ms wall, {bare:5.1f} MiB peak RSS")
    print(
        f"day06.py both:      {run_ms:6.1f} ms wall, {peak:5.1f} MiB peak RSS "
        f"(+{peak - bare:.1f} MiB of solution)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
