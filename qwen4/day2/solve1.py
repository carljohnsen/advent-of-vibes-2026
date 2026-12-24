#!/usr/bin/env python3
"""Day 2, Part 1 — Fulminating Farmland.

The waypoints repeat in the pattern "roygbv" and the robot starts at a red
waypoint. Each instruction is a colour; the robot travels to the *next*
waypoint of that colour, i.e. a step of (target - current) mod 6, where a
remainder of 0 means a full loop of 6.

Usage: python3 solve1.py [program-file]   (default: input.txt, reads stdin if "-")
"""

import sys

COLORS = "roygbv"
INDEX = {colour: i for i, colour in enumerate(COLORS)}
PERIOD = len(COLORS)


def total_distance(program: str) -> int:
    """Total distance travelled while following *program* from a red waypoint."""
    position = INDEX["r"]
    distance = 0
    for colour in program:
        target = INDEX[colour]
        distance += (target - position) % PERIOD or PERIOD
        position = target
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
    print(total_distance("".join(text.split())))


if __name__ == "__main__":
    main()
