#!/usr/bin/env python3
"""Advent of Code — Day 1, Part 2 ("Dusty Shed").

Reads a whitespace-separated list of container IDs (default file:
``input.txt``) and prints the product of the three IDs that appear least
often. Ties are broken by ascending ID so the result is deterministic.
"""

import math
import sys
from collections import Counter
from pathlib import Path


def read_ids(path: Path) -> list[int]:
    """Parse the whitespace-separated numeric IDs stored in ``path``."""
    try:
        return [int(token) for token in path.read_text().split()]
    except ValueError as exc:
        raise SystemExit(f"{path}: non-numeric ID in input ({exc})") from exc


def three_least_common_product(ids: list[int]) -> int:
    """Return the product of the three least frequent IDs in ``ids``."""
    counts = Counter(ids)
    ranked = sorted(counts.items(), key=lambda item: (item[1], item[0]))
    return math.prod(item_id for item_id, _ in ranked[:3])


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    print(three_least_common_product(read_ids(path)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
