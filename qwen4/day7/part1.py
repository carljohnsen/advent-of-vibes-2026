#!/usr/bin/env python3
"""Advent of Vibes 2026 — Day 7, part 1: coordinates of the SHOVEL.

Usage: python3 part1.py [input-file]    (default: input.txt)
"""

import sys

from lava import fmt, locate


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else "input.txt"
    try:
        with open(path, encoding="utf-8") as fh:
            instructions = fh.read()
    except OSError as exc:
        print(f"part1: cannot read {path!r}: {exc}", file=sys.stderr)
        return 1
    print(fmt(locate(instructions, "SHOVEL")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
