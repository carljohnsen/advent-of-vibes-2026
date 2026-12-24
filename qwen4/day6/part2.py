#!/usr/bin/env python3
"""Day 6, Part 2 -- Obscured Airfield.

Reads the lighting-system instruction manual, reconstructs the grid, orients it
so that lights 1, 2 and 3 land on their required world coordinates, and prints
the world coordinates of light 2026.

Usage:
    python3 part2.py [input_file] [output_file]

Defaults: ``input.txt`` in, answer also written to ``output2.txt``.
"""

from __future__ import annotations

import sys

from airfield import orient_and_locate, parse_manual

# The Elves' fixed placement for lights 1, 2 and 3 (Part 2 of the puzzle).
ANCHORS: dict[int, tuple[int, int]] = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
# The light whose world coordinates we are asked for.
TARGET = 2026


def main(argv: list[str]) -> int:
    in_path = argv[1] if len(argv) > 1 else "input.txt"
    out_path = argv[2] if len(argv) > 2 else "output2.txt"

    try:
        with open(in_path, encoding="utf-8") as handle:
            adjacency = parse_manual(handle)
    except OSError as exc:
        print(f"error: cannot read {in_path!r}: {exc}", file=sys.stderr)
        return 1

    row, col = orient_and_locate(adjacency, ANCHORS, TARGET)

    try:
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(f"{row},{col}\n")
    except OSError as exc:
        print(f"error: cannot write {out_path!r}: {exc}", file=sys.stderr)
        return 1

    print(f"{row},{col}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
