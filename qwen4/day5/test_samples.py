#!/usr/bin/env python3
"""Validate both parts against the worked example from the problem texts.

The example buttons [9] [*9] [/2] [1->9] [oct] [bksp] yield 4268 for part 1
(sum of distinct values reachable in <= 3 presses) and 35332647 for part 2
(sum of all distinct values reachable with the four-digit screen limit).
"""

from __future__ import annotations

from pathlib import Path

import part1
import part2
from microwave import parse

HERE = Path(__file__).parent


def check(name: str, got: int, expected: int) -> bool:
    ok = got == expected
    print(f"{name}: got {got}, expected {expected} -> {'ok' if ok else 'FAIL'}")
    return ok


def main() -> int:
    buttons = parse((HERE / "sample.txt").read_text())
    results = [
        check(
            "part 1",
            sum(part1.reachable(buttons)),
            int((HERE / "expected1.txt").read_text()),
        ),
        check(
            "part 2",
            sum(part2.reachable(buttons)),
            int((HERE / "expected2.txt").read_text()),
        ),
    ]
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
