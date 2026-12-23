#!/usr/bin/env python3
"""Day 2: Fulminating Farmland -- part 1.

The farm's waypoints repeat on a six-colour cycle ``roygbv``.  The robot starts
on a red waypoint and walks to the next waypoint of each colour named by its
program, so the whole puzzle reduces to summing the hops between consecutive
colours.
"""

from sys import argv, stdin

CYCLE = "roygbv"
N = len(CYCLE)


def hop(from_colour: str, to_colour: str) -> int:
    """Distance from a waypoint of ``from_colour`` to the next ``to_colour``."""
    return (CYCLE.index(to_colour) - CYCLE.index(from_colour)) % N or N


def travelled(program: str) -> int:
    """Total distance walked by a robot starting on red and reading ``program``."""
    return sum(map(hop, "r" + program, program))


def main() -> None:
    program = (argv[1] if len(argv) > 1 else stdin.read()).strip()
    print(travelled(program))


if __name__ == "__main__":
    main()
