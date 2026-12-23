"""Core model of the soft-serve mainboard: tiles, connections, and print cost.

A board is a grid of tiles:

    #  obstruction        .  damaged trace (shape unknown)
    |  -  F  7  L  J      intact traces (shape known)

Every trace connects in exactly two of the four directions, and a connection
between two neighbouring tiles exists only if both tiles ask for it.  Tiles
that hang off the edge of the board can therefore never connect outwards, so
the edge of the board behaves exactly like an obstruction.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from itertools import combinations
from typing import Final

OBSTRUCTION = "#"
DAMAGED = "."

DIRECTIONS: Final[dict[str, tuple[int, int]]] = {
    "U": (-1, 0),
    "D": (1, 0),
    "L": (0, -1),
    "R": (0, 1),
}

OPPOSITE: Final[dict[str, str]] = {"U": "D", "D": "U", "L": "R", "R": "L"}

#: The two sides each trace shape connects through.
SHAPE_SIDES: Final[dict[str, frozenset[str]]] = {
    "|": frozenset("UD"),
    "-": frozenset("LR"),
    "F": frozenset("DR"),
    "7": frozenset("DL"),
    "L": frozenset("UR"),
    "J": frozenset("UL"),
}

#: The unique shape for a pair of sides, e.g. {"D", "R"} -> "F".
SIDES_SHAPE: Final[dict[frozenset[str], str]] = {
    sides: shape for shape, sides in SHAPE_SIDES.items()
}

#: Base microseconds to print each trace shape.
BASE_COST: Final[dict[str, int]] = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


@dataclass(frozen=True)
class Mainboard:
    """A parsed mainboard as a mutable grid of tiles."""

    tiles: list[list[str]]

    @classmethod
    def parse(cls, text: str) -> Mainboard:
        """Read a board from text; blank lines and trailing newline are ignored."""
        rows = [row.strip() for row in text.splitlines() if row.strip()]
        if len({len(row) for row in rows}) > 1:
            raise ValueError("ragged board")
        return cls([list(row) for row in rows])

    @property
    def height(self) -> int:
        return len(self.tiles)

    @property
    def width(self) -> int:
        return len(self.tiles[0])

    def copy(self) -> Mainboard:
        return Mainboard([row[:] for row in self.tiles])

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.height and 0 <= col < self.width

    def tile_at(self, row: int, col: int) -> str:
        return self.tiles[row][col]

    def cells(self) -> Iterator[tuple[int, int]]:
        """Yield every cell, row by row."""
        return (
            (row, col) for row in range(self.height) for col in range(self.width)
        )

    def traces(self) -> Iterator[tuple[int, int, str]]:
        """Yield ``(row, col, shape)`` for every tile whose shape is known."""
        for row, col in self.cells():
            shape = self.tiles[row][col]
            if shape in BASE_COST:
                yield row, col, shape

    def damaged(self) -> Iterator[tuple[int, int]]:
        """Yield every cell that is still a damaged trace."""
        for row, col in self.cells():
            if self.tiles[row][col] == DAMAGED:
                yield row, col

    def neighbour(self, row: int, col: int, side: str) -> tuple[int, int]:
        """The cell touching ``row, col`` on ``side`` (may be off-board)."""
        dr, dc = DIRECTIONS[side]
        return row + dr, col + dc

    def tile_neighbour(self, row: int, col: int, side: str) -> str:
        """The tile touching ``row, col`` on ``side``; off-board counts as obstruction."""
        n_row, n_col = self.neighbour(row, col, side)
        return self.tiles[n_row][n_col] if self.in_bounds(n_row, n_col) else OBSTRUCTION

    def sides_open_to(self, row: int, col: int) -> frozenset[str]:
        """Sides on which a trace here could plausibly connect outwards.

        A side is open when the neighbour is a trace that is willing to connect
        back (or is damaged and so could become any shape).  Obstructions, the
        edge of the board, and traces turned away from us are all closed.
        """
        open_sides = set()
        for side in DIRECTIONS:
            tile = self.tile_neighbour(row, col, side)
            if tile == DAMAGED or OPPOSITE[side] in SHAPE_SIDES.get(tile, frozenset()):
                open_sides.add(side)
        return frozenset(open_sides)

    def sides_forced_on(self, row: int, col: int) -> frozenset[str]:
        """Sides a trace here must use because a neighbour already reaches in.

        Connections are mutual: a trace that points at a damaged trace leaves no
        choice about that side.
        """
        forced = set()
        for side in DIRECTIONS:
            sides = SHAPE_SIDES.get(self.tile_neighbour(row, col, side), frozenset())
            if OPPOSITE[side] in sides:
                forced.add(side)
        return frozenset(forced)

    def shapes_possible_at(self, row: int, col: int) -> tuple[str, ...]:
        """Every trace shape that could sit at this damaged cell.

        A trace makes exactly two connections, it may not use a closed side, and
        it must use every side a neighbour forces on it.
        """
        forced = self.sides_forced_on(row, col)
        open_sides = self.sides_open_to(row, col)
        if len(forced) > 2 or not forced <= open_sides or len(open_sides) < 2:
            return ()
        still_needed = 2 - len(forced)
        free = sorted(open_sides - forced)
        return tuple(
            SIDES_SHAPE[forced | frozenset(extra)]
            for extra in combinations(free, still_needed)
        )

    def deduce_shape(self, row: int, col: int) -> str | None:
        """The only shape this damaged trace can take, if there is exactly one.

        That happens when only two of its sides are open, or when two sides are
        already forced on it by neighbours reaching in.
        """
        shapes = self.shapes_possible_at(row, col)
        return shapes[0] if len(shapes) == 1 else None

    def deduce(self) -> int:
        """Repair every damaged trace that admits only one shape.

        Repeatedly look at each damaged trace: if its open sides or its forced
        sides pin it to one shape, write that shape in, which in turn opens or
        closes sides of its neighbours.  Returns the number of tiles repaired.
        """
        repaired = 0
        changed = True
        while changed:
            changed = False
            for row, col in self.cells():
                if self.tiles[row][col] != DAMAGED:
                    continue
                shape = self.deduce_shape(row, col)
                if shape is not None:
                    self.tiles[row][col] = shape
                    repaired += 1
                    changed = True
        return repaired

    def stuck(self) -> Iterator[tuple[int, int]]:
        """The damaged traces that no shape can fill any more."""
        return (
            cell for cell in self.damaged() if not self.shapes_possible_at(*cell)
        )

    def print_time(self) -> int:
        """Total microseconds to print every known trace on the board.

        A tile's base print time is scaled by its position factor: one per row
        down from the top edge, a thousand per column from the left edge, plus
        one.
        """
        return sum(
            BASE_COST[shape] * (1 + row + 1000 * col)
            for row, col, shape in self.traces()
        )

    def render(self) -> str:
        return "\n".join("".join(row) for row in self.tiles)

    def __str__(self) -> str:
        return self.render()
