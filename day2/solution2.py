#!/usr/bin/env python3
"""Day 2: Fulminating Farmland -- part 2.

Some keys are broken, so the only freedom left is re-ordering the colours the
Elves already typed.  Their trick: before every move hand the robot whichever
still-available instruction makes it walk the furthest.
"""

from collections import Counter
from collections.abc import Iterator
from sys import argv, stdin

from solution1 import CYCLE, N


def candidates(here: str, pool: Counter[str]) -> Iterator[tuple[str, int]]:
    """Offer colours still in ``pool``, longest hop first, as ``(colour, hop)``.

    ``CYCLE[(i + k) % N]`` sits exactly ``k`` waypoints ahead of the colour at
    index ``i``, so walking ``k`` down from ``N`` enumerates every possible hop
    from the best to the worst.
    """
    start = CYCLE.index(here)
    for hop in range(N, 0, -1):
        colour = CYCLE[(start + hop) % N]
        if pool[colour]:
            yield colour, hop


def plan(program: str) -> Iterator[tuple[str, int]]:
    """The robot's furthest-first moves through ``program``, colour by colour."""
    pool = Counter(program)
    here = "r"
    while any(pool.values()):
        move, hop = next(candidates(here, pool))
        pool[move] -= 1
        here = move
        yield move, hop


def rearranged(program: str) -> str:
    """The best re-ordering of ``program`` under the Elves' furthest-first trick."""
    return "".join(move for move, _ in plan(program))


def travelled(program: str) -> int:
    """Distance walked by a robot starting on red and fed that re-ordering."""
    return sum(hop for _, hop in plan(program))


def main() -> None:
    program = (argv[1] if len(argv) > 1 else stdin.read()).strip()
    print(travelled(program))


if __name__ == "__main__":
    main()
