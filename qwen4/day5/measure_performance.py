#!/usr/bin/env python3
"""Run both parts on the puzzle input and report wall time and peak memory."""

from __future__ import annotations

import resource
import time
from pathlib import Path

import part1
import part2
from microwave import parse

HERE = Path(__file__).parent


def timed(name: str, solve) -> None:
    start = time.perf_counter()
    answer = solve()
    elapsed = time.perf_counter() - start
    peak_mib = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(
        f"{name}: answer={answer} wall={elapsed * 1000:.3f} ms peak_rss={peak_mib:.1f} MiB"
    )


def main() -> None:
    line = (HERE / "input.txt").read_text()
    timed("part 1", lambda: sum(part1.reachable(parse(line))))
    timed("part 2", lambda: sum(part2.reachable(parse(line))))


if __name__ == "__main__":
    main()
