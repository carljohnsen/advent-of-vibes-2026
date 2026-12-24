#!/usr/bin/env python3
"""Day 2, Part 2 — Fulminating Farmland (rearranged program).

The Elves may rearrange the colours of the program, and the robot always
takes the remaining instruction that moves it the furthest. From a waypoint
at index p, the colour (p - k) mod 6 sits at distance 6 - k (k = 0 is the
same colour: a full loop of 6). So the greedy choice is simply the first
colour in the sequence p, p-1, p-2, ... p-5 (mod 6) that still has
instructions left.

Usage: python3 solve2.py [program-file]   (default: input.txt, reads stdin if "-")
"""

import sys
from collections import Counter

COLORS = "roygbv"
PERIOD = len(COLORS)


def best_distance(program: str) -> int:
    """Total distance of the best rearrangement of *program* under the trick."""
    left = Counter(program)
    position = COLORS.index("r")
    distance = 0
    for _ in program:
        for k in range(PERIOD):
            target = (position - k) % PERIOD
            colour = COLORS[target]
            if left[colour]:
                left[colour] -= 1
                distance += PERIOD - k
                position = target
                break
    return distance


def main() -> None:
    source = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    if source == "-":
        text = sys.stdin.read()
    else:
        try:
            with open(source) as handle:
                text = handle.read()
        except OSError as error:
            raise SystemExit(f"error: cannot read {source}") from error
    print(best_distance("".join(text.split())))


if __name__ == "__main__":
    main()
