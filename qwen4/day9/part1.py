#!/usr/bin/env python3
"""Advent of Vibes -- Day 9, Part 1: Peaceful Parlor.

The damaged side of the mainboard is a grid of tiles:

    #  obstruction (no trace may pass through or link to it)
    .  damaged trace (shape unknown)
    |  vertical trace    -  horizontal trace
    F  down+right        7  down+left
    L  up+right          J  up+left

Every trace links to exactly two neighbouring tiles, links are mutual,
and no trace may link off the board or to an obstruction.  A damaged
trace is fully deducible when either

  * exactly two of its four directions are still possible -- the other
    two are off-board, obstructed, or lead to a trace that does not link
    back -- so its shape must be the one using those two directions, or
  * two known traces already link to it, forcing its shape.

Iterating both rules to a fixpoint deduces every trace that can be
deduced.  The answer is the sum, over all known and deduced traces, of
base print time * position factor, where the position factor of a tile
at (row, col) is 1 + row + 1000 * col.
"""
from __future__ import annotations

import sys

# Direction indices: 0 = up, 1 = right, 2 = down, 3 = left.
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)
OPP = (2, 3, 0, 1)

# Trace shape -> the two directions it links to.
SHAPES = {"|": (0, 2), "-": (1, 3), "F": (1, 2), "7": (2, 3), "L": (0, 1), "J": (0, 3)}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
SHAPE_OF = {frozenset(dirs): ch for ch, dirs in SHAPES.items()}


def read_grid(path: str) -> list[str]:
    """Read the mainboard sketch, one row per line."""
    try:
        with open(path, encoding="utf-8") as fh:
            return [line.rstrip("\n") for line in fh if line.strip()]
    except OSError as exc:
        raise SystemExit(f"error: cannot read mainboard sketch {path!r}: {exc}") from exc


def deduce(grid: list[str]) -> dict[tuple[int, int], str]:
    """Return {cell: shape} for every tile whose trace is known or deducible."""
    rows, cols = len(grid), len(grid[0])
    shape: dict[tuple[int, int], str] = {
        (r, c): ch
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch in SHAPES
    }
    # Links of every tile whose shape is already known.
    conns = {rc: frozenset(SHAPES[ch]) for rc, ch in shape.items()}

    def neighbour_links_back(r: int, c: int, d: int) -> bool:
        """True if a trace at (r, c) may point in direction d.

        Off-board and obstructed neighbours are excluded; a neighbour
        whose shape is already known (given or deduced) is only allowed
        when it links back.
        """
        nr, nc = r + DR[d], c + DC[d]
        if not (0 <= nr < rows and 0 <= nc < cols):
            return False
        if grid[nr][nc] == "#":
            return False
        return OPP[d] in conns[(nr, nc)] if (nr, nc) in conns else True

    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "." or (r, c) in conns:
                    continue
                free: set[int] = set()    # directions that are still possible
                forced: set[int] = set()  # directions a known trace links into
                for d in range(4):
                    if not neighbour_links_back(r, c, d):
                        continue
                    free.add(d)
                    nr, nc = r + DR[d], c + DC[d]
                    if (nr, nc) in conns:
                        forced.add(d)
                if len(forced) == 2:
                    resolved = forced
                elif len(free) == 2:
                    resolved = free
                else:
                    continue  # not deducible (yet)
                conns[(r, c)] = frozenset(resolved)
                shape[(r, c)] = SHAPE_OF[conns[(r, c)]]
                changed = True
    return shape


def print_time(grid: list[str], shape: dict[tuple[int, int], str]) -> int:
    """Total microseconds: base time * position factor (1 + row + 1000*col)."""
    return sum(COST[ch] * (1 + r + 1000 * c) for (r, c), ch in shape.items())


def main(argv: list[str]) -> int:
    grid = read_grid(argv[1] if len(argv) > 1 else "input.txt")
    print(print_time(grid, deduce(grid)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
