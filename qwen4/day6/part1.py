#!/usr/bin/env python3
"""Day 6, Part 1 -- Obscured Airfield.

Reads the lighting-system instruction manual, reconstructs the grid and prints
the ID of the light exactly in the middle of the grid.

Usage:
    python3 part1.py [input_file] [output_file]

Defaults: ``input.txt`` in, answer also written to ``output1.txt``.
"""

from __future__ import annotations

import sys

from airfield import centre_light, parse_manual


def main(argv: list[str]) -> int:
    in_path = argv[1] if len(argv) > 1 else "input.txt"
    out_path = argv[2] if len(argv) > 2 else "output1.txt"

    try:
        with open(in_path, encoding="utf-8") as handle:
            adjacency = parse_manual(handle)
    except OSError as exc:
        print(f"error: cannot read {in_path!r}: {exc}", file=sys.stderr)
        return 1

    answer = centre_light(adjacency)

    try:
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(f"{answer}\n")
    except OSError as exc:
        print(f"error: cannot write {out_path!r}: {exc}", file=sys.stderr)
        return 1

    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
