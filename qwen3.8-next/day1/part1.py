#!/usr/bin/env python3
"""Day 1: Dusty Shed — part 1.

Identify the three most common container IDs in the inventory list and
multiply them together.  Equal frequencies are broken by ascending ID so
the result is deterministic (the real input has no such tie at the cut).
"""

from collections import Counter
from math import prod
from sys import argv, stdin

TOP_K = 3


def most_common(ids: list[int], k: int = TOP_K) -> list[int]:
    """The `k` most frequent IDs, most frequent first (ties: smaller ID first)."""
    counts = Counter(ids)
    return sorted(counts, key=lambda id_: (-counts[id_], id_))[:k]


def parse_ids(text: str) -> list[int]:
    """The whitespace-separated container IDs; a non-numeric token is a hard error."""
    try:
        return [int(token) for token in text.split()]
    except ValueError as error:
        raise SystemExit(f"part1: malformed ID {error}") from error


def solve(text: str) -> int:
    """Answer for a whole puzzle input: product of the three most common IDs."""
    return prod(most_common(parse_ids(text)))


def read_input(path: str | None) -> str:
    """Slurp the puzzle input from `path`, or from stdin when no path is given."""
    if path is None:
        return stdin.read()
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except OSError as error:
        raise SystemExit(f"part1: cannot read input: {error}") from error


if __name__ == "__main__":
    print(solve(read_input(argv[1] if len(argv) > 1 else None)))
