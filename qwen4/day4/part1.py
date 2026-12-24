#!/usr/bin/env python3
"""Advent of Vibes 2026 - Day 4, Part 1: Perilous Pier.

For every damaged barcode line, find the fewest printer instructions (a
repeating sequence of colours) that reproduces every legible cell of the
line, then sum those minima over the whole list.

Usage: python3 part1.py [input-file] [output-file]
"""

from __future__ import annotations

import sys
import time
from pathlib import Path


def fewest_instructions(barcode: str) -> int:
    """Return the fewest instructions that can reprint one barcode.

    The printer repeats a pattern of length ``k`` and cuts it off at the
    barcode's length, so the pattern reproduces the barcode exactly when
    every pair of legible cells sharing a residue class modulo ``k`` shows
    the same colour: each class then takes that colour and ``?`` cells
    freely match whatever lands on them.  Try k = 1, 2, ... and return the
    first size that is consistent; k = len(barcode) always works.
    """
    for k in range(1, len(barcode) + 1):
        slots: dict[int, str] = {}
        for i, colour in enumerate(barcode):
            if colour != "?" and slots.setdefault(i % k, colour) != colour:
                break
        else:
            return k
    return len(barcode)  # pragma: no cover - defensive, k = n always works


def main(argv: list[str]) -> int:
    started = time.perf_counter()
    source = Path(argv[1] if len(argv) > 1 else "input.txt")
    target = Path(argv[2] if len(argv) > 2 else "output1.txt")
    barcodes = [line for line in source.read_text().splitlines() if line]
    total = sum(fewest_instructions(barcode) for barcode in barcodes)
    target.write_text(f"{total}\n")
    elapsed = time.perf_counter() - started
    print(f"{total}\n({len(barcodes)} barcodes in {elapsed:.3f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
