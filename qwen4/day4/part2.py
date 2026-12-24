#!/usr/bin/env python3
"""Advent of Vibes 2026 - Day 4, Part 2: Perilous Pier, one giant barcode.

The whole document, with newlines stripped, is a single very long barcode.
Same printer model: find the shortest repeating instruction sequence that
reproduces every legible cell.

Usage: python3 part2.py [input-file] [output-file]
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

COLOURS = "roygbv"


def fewest_instructions(barcode: str) -> int:
    """Return the fewest instructions for one long barcode, via bitsets.

    A pattern of length ``k`` works exactly when ``k`` does not divide the
    distance between two legible cells of different colours ("bad
    distances"): cells ``d`` apart share a pattern slot iff ``k`` divides
    ``d``, and a slot may hold only one colour.

    Every bad distance is found with per-colour bitmasks.  For a distance
    ``d``, ``known & (known >> d)`` marks cell pairs where both cells are
    legible; ``OR_c mask_c & (mask_c >> d)`` marks those where both show
    the same colour.  Any leftover pair is a conflict, so ``bad[d]`` is set
    when the two bitsets differ.  The answer is then the smallest ``k``
    with no bad multiple.
    """
    n = len(barcode)
    masks = dict.fromkeys(COLOURS, 0)
    for i, colour in enumerate(barcode):
        if colour in masks:
            masks[colour] |= 1 << i
    known = 0
    for mask in masks.values():
        known |= mask

    bad = bytearray(n)  # bad[d]: some legible pair d apart conflicts
    for d in range(1, n):
        both = known & (known >> d)
        if not both:
            continue
        same = 0
        for mask in masks.values():
            same |= mask & (mask >> d)
        bad[d] = both != same

    for k in range(1, n + 1):
        if not any(bad[d] for d in range(k, n, k)):
            return k
    return n  # pragma: no cover - defensive, k = n never has a bad multiple


def main(argv: list[str]) -> int:
    started = time.perf_counter()
    source = Path(argv[1] if len(argv) > 1 else "input.txt")
    target = Path(argv[2] if len(argv) > 2 else "output2.txt")
    barcode = "".join(source.read_text().splitlines())
    answer = fewest_instructions(barcode)
    target.write_text(f"{answer}\n")
    elapsed = time.perf_counter() - started
    print(f"{answer}\n({len(barcode)} cells in {elapsed:.3f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
