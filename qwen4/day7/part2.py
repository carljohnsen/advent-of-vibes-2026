#!/usr/bin/env python3
"""Advent of Vibes 2026 — Day 7, part 2: coordinates of the giant X.

Usage: python3 part2.py [input-file]    (default: input.txt)
"""

import sys

from lava import fmt, locate


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else "input.txt"
    try:
        with open(path, encoding="utf-8") as fh:
            instructions = fh.read()
    except OSError as exc:
        print(f"part2: cannot read {path!r}: {exc}", file=sys.stderr)
        return 1
    print(fmt(locate(instructions, "X")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
