"""Count the squares hidden in a foggy-forest map.

A map is ASCII text where '#' is a tree and '.' is bare ground; a square is
four trees sitting on the corners of a square.  Two counters are provided:

``count_aligned``  -- grid-aligned squares only (day 3, part 1)
``count_any``      -- squares at any rotation        (day 3, part 2)

Both work on the frozenset returned by ``trees_from``.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable

Tree = tuple[int, int]
Map = frozenset[Tree]


def trees_from(text: str) -> Map:
    """Parse a map into the positions of its trees, as (row, column) pairs."""
    return frozenset(
        (row, col)
        for row, line in enumerate(text.splitlines())
        for col, cell in enumerate(line)
        if cell == "#"
    )


def row_masks(trees: Iterable[Tree]) -> dict[int, int]:
    """Group trees by row, one integer bitmask of their columns per row."""
    masks: dict[int, int] = defaultdict(int)
    for row, col in trees:
        masks[row] |= 1 << col
    return masks


def count_aligned(trees: Map) -> int:
    """Count grid-aligned squares.

    Two rows a ``gap`` apart bracket a square of that size exactly where both
    rows carry trees in columns ``c`` and ``c + gap`` -- which is the popcount
    of the columns shared by the two rows, shifted by the gap.
    """
    masks = row_masks(trees)
    rows = sorted(masks)
    return sum(
        (shared & (shared >> gap)).bit_count()
        for index, top in enumerate(rows)
        for bottom in rows[index + 1 :]
        if (gap := bottom - top) > 0 and (shared := masks[top] & masks[bottom]) > 0
    )


def count_any(trees: Map) -> int:
    """Count squares at any rotation.

    Every square is pinned down by either of its two diagonals, so sweeping all
    pairs of trees as diagonals finds each square exactly twice: the remaining
    corners are the diagonal's midpoint swung a quarter-turn either way.

    A diagonal spans an even Manhattan distance, so its two ends sit on the same
    colour of the checkerboard the grid is painted in.  Sweeping each colour on
    its own halves the pairs considered and settles every midpoint at once, so
    no parity test is needed -- the halves below are always whole.
    """
    diagonals = 0
    for shade in (0, 1):
        points = sorted(tree for tree in trees if sum(tree) % 2 == shade)
        for index, (row_a, col_a) in enumerate(points):
            for row_b, col_b in points[index + 1 :]:
                rise, run = row_b - row_a, col_b - col_a
                left = ((row_a + row_b - run) // 2, (col_a + col_b + rise) // 2)
                right = ((row_a + row_b + run) // 2, (col_a + col_b - rise) // 2)
                if left in trees and right in trees:
                    diagonals += 1
    return diagonals // 2
