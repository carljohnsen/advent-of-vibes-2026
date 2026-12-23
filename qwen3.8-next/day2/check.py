#!/usr/bin/env python3
"""Validate both solutions against the samples quoted in the problem statements."""

from collections.abc import Callable
from pathlib import Path

import solution1
import solution2

HERE = Path(__file__).resolve().parent

# The statements also name the exact re-ordering for two of the part 2 samples.
REARRANGEMENTS = {"rybryb": "rrbbyy", "vrvbvg": "rvvvbg"}


def samples(part: int) -> list[tuple[str, int]]:
    """Read ``<program> <expected distance>`` pairs for ``part``, ignoring comments."""
    path = HERE / f"samples{part}.txt"
    rows: list[tuple[str, int]] = []
    try:
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                head = line.split("#", 1)[0].strip()
                if head:
                    program, _, expected = head.partition(" ")
                    rows.append((program, int(expected)))
    except OSError as unreadable:
        raise SystemExit(f"cannot read {path}: {unreadable}") from unreadable
    except ValueError as malformed:
        raise SystemExit(f"malformed expected value in {path}: {malformed}") from malformed
    return rows


def check(name: str, got: object, want: object) -> bool:
    """Report one comparison and tell whether it held."""
    passed = got == want
    print(f"  {'PASS' if passed else 'FAIL'}  {name}: got {got!r}, want {want!r}")
    return passed


def main() -> bool:
    """Run every sample and the named re-orderings; true when all of them hold."""
    solvers: list[tuple[int, Callable[[str], int]]] = [
        (1, solution1.travelled),
        (2, solution2.travelled),
    ]
    good = True
    for part, solve in solvers:
        print(f"part {part}")
        for program, expected in samples(part):
            good &= check(program, solve(program), expected)
    print("re-orderings")
    for program, expected in REARRANGEMENTS.items():
        good &= check(program, solution2.rearranged(program), expected)
    return good


if __name__ == "__main__":
    passed = main()
    print("all samples match" if passed else "SAMPLE MISMATCH")
    raise SystemExit(0 if passed else 1)
