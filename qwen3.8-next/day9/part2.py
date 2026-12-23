"""Day 9 part 2: repair the board so its traces form a single closed circuit.

Part 1 deduced every trace that follows from its neighbours.  What is left are
islands of damaged traces where several repairs are locally consistent, and the
extra rule of part 2 picks one of them out: every trace on the board must form
one connected circuit.

That rule is enforced while the search runs rather than checked at the end.
The search grows the wire outwards from *loose ends*: trace cells whose wire
leaves them for a cell that is still damaged.  A partial repair is therefore
always a set of disjoint wire fragments, every cell it touches has a settled
shape, and a fragment cannot close into a loop while damaged traces are still
unplaced -- which is exactly what makes the search converge.
"""

from __future__ import annotations

import sys
from collections import namedtuple
from collections.abc import Sequence
from pathlib import Path

from mainboard import (
    DAMAGED,
    OBSTRUCTION,
    OPPOSITE,
    SHAPE_SIDES,
    Mainboard,
)

Cell = tuple[int, int]
#: A trace cell and the side its wire leaves it through, into a damaged cell.
End = tuple[Cell, str]

#: What a step changed: entries to put back in the open ends, entries to drop
#: from it, the length of the fragment trail beforehand, and the cell that was
#: repaired.
Step = namedtuple("Step", "restores removes trail cell")

SIDES = "UDLR"


class Circuit:
    """Search for the single-circuit repair of a partially damaged board."""

    def __init__(self, board: Mainboard) -> None:
        board.deduce()
        self.board = board
        self.pending = set(board.damaged())
        self.shapes = {
            cell: board.shapes_possible_at(*cell) for cell in self.pending
        }
        #: Union-find over the intact tiles and the cells placed so far: each
        #: set is the fragment of circuit its members belong to.
        self.parent = {
            cell: cell
            for cell in board.cells()
            if board.tile_at(*cell) != OBSTRUCTION
        }
        self.trail: list[Cell] = []
        self.ends: dict[End, int] = {}
        self.ticks = 0
        self.wire_intact()

    # -- fragments ------------------------------------------------------------

    def find(self, cell: Cell) -> Cell:
        """The representative of the fragment holding ``cell``."""
        while self.parent[cell] != cell:
            cell = self.parent[cell]
        return cell

    def link(self, left: Cell, right: Cell) -> bool:
        """Merge two fragments; False if they were one fragment already."""
        root_left, root_right = self.find(left), self.find(right)
        if root_left == root_right:
            return False
        self.parent[root_left] = root_right
        self.trail.append(root_left)
        return True

    def cut_to(self, mark: int) -> None:
        """Undo every merge made since the trail was ``mark`` tiles long."""
        while len(self.trail) > mark:
            root = self.trail.pop()
            self.parent[root] = root

    def wire_intact(self) -> None:
        """Join the intact traces, and open an end wherever one points at damage."""
        for row, col, shape in self.board.traces():
            for side in SHAPE_SIDES[shape]:
                onward = self.board.neighbour(row, col, side)
                tile = self.board.tile_neighbour(row, col, side)
                if tile == DAMAGED:
                    self.ticks += 1
                    self.ends[((row, col), side)] = self.ticks
                else:
                    mutual = (
                        (row, col) < onward
                        and tile in SHAPE_SIDES
                        and OPPOSITE[side] in SHAPE_SIDES[tile]
                    )
                    if mutual and not self.link((row, col), onward):
                        raise SystemExit("the intact traces form a loop")

    # -- placing one trace ----------------------------------------------------

    def damaged_neighbours(self, cell: Cell) -> list[Cell]:
        return [
            self.board.neighbour(*cell, side)
            for side in SIDES
            if self.board.tile_neighbour(*cell, side) == DAMAGED
        ]

    def continuations(self, end: End) -> tuple[str, ...]:
        """Shapes the damaged cell at the tip of ``end`` can take to catch it."""
        cell, side = end
        want = OPPOSITE[side]
        tip = self.board.neighbour(*cell, side)
        return tuple(
            shape for shape in self.shapes[tip] if want in SHAPE_SIDES[shape]
        )

    def blocked(
        self, fresh: dict[Cell, tuple[str, ...]], closes: bool
    ) -> bool:
        """Refuse a move that strands a trace or closes the circuit too early."""
        if not all(fresh.values()):
            return True  # a trace still to be placed around the tip has no shape
        return closes and len(self.pending) > 1  # only the last trace may close

    def extend(self, end: End, shape: str) -> Step | None:
        """Move the wire at ``end`` into the damaged cell at its tip."""
        cell, side = end
        tip = self.board.neighbour(*cell, side)
        exit_side = next(
            outgoing
            for outgoing in SHAPE_SIDES[shape]
            if outgoing != OPPOSITE[side]
        )
        onward = self.board.neighbour(*tip, exit_side)
        tile = self.board.tile_neighbour(*tip, exit_side)
        self.board.tiles[tip[0]][tip[1]] = shape
        fresh = {
            neighbour: self.board.shapes_possible_at(*neighbour)
            for neighbour in self.damaged_neighbours(tip)
        }
        trail = len(self.trail)
        self.link(tip, cell)
        joined = tile in SHAPE_SIDES
        closes = joined and not self.link(tip, onward)
        if self.blocked(fresh, closes):
            self.board.tiles[tip[0]][tip[1]] = DAMAGED
            self.cut_to(trail)
            return None

        restores = [(end, self.ends.pop(end))]
        removes: list[End] = []
        if joined:
            # The trace the wire runs into was reaching into this cell too.
            caught = (onward, OPPOSITE[exit_side])
            restores.append((caught, self.ends.pop(caught)))
        else:
            self.ticks += 1
            self.ends[(tip, exit_side)] = self.ticks
            removes.append((tip, exit_side))
        del self.shapes[tip]
        self.shapes.update(fresh)
        self.pending.discard(tip)
        return Step(restores, removes, trail, tip)

    def retract(self, step: Step) -> None:
        """Undo an ``extend``: the cell turns damaged again, the wire splits."""
        row, col = step.cell
        self.board.tiles[row][col] = DAMAGED
        self.cut_to(step.trail)
        for end in step.removes:
            del self.ends[end]
        for end, tick in step.restores:
            self.ends[end] = tick
        self.pending.add(step.cell)
        for cell in (step.cell, *self.damaged_neighbours(step.cell)):
            self.shapes[cell] = self.board.shapes_possible_at(*cell)

    # -- the search -----------------------------------------------------------

    def search(self) -> bool:
        """Extend loose ends until the board is repaired; False if it cannot be."""
        best: End | None = None
        tightest: tuple[int, int] | None = None
        for end, tick in self.ends.items():
            shapes = self.continuations(end)
            if not shapes:
                return False  # a loose end reaches a cell with no shape left
            rank = (len(shapes), -tick)
            if tightest is None or rank < tightest:
                best, tightest = end, rank
        if best is None:
            return one_loop(self.board)
        return self.branch(best)

    def branch(self, end: End) -> bool:
        """Try every shape the tip of ``end`` can take, newest end first."""
        for shape in self.continuations(end):
            step = self.extend(end, shape)
            if step is None:
                continue
            if self.search():
                return True
            self.retract(step)
        return False

    def repair(self) -> Mainboard:
        """Return the board repaired into a single circuit."""
        if not self.search():
            raise SystemExit("no repair leaves a single circuit")
        return self.board


def one_loop(board: Mainboard) -> bool:
    """Walk the circuit from its first trace: does it pass every trace once?"""
    start = next(iter(board.traces()))[:2]
    cell, entered, visited = start, next(iter(SHAPE_SIDES[board.tile_at(*start)])), 0
    while True:
        visited += 1
        exit_side = next(
            side
            for side in SHAPE_SIDES[board.tile_at(*cell)]
            if side != entered
        )
        cell = board.neighbour(*cell, exit_side)
        if cell == start:
            return visited == sum(1 for _ in board.traces())
        entered = OPPOSITE[exit_side]


def solve(text: str) -> int:
    """Repair ``text`` into a single circuit and return its total print time."""
    sys.setrecursionlimit(50000)  # one frame per trace placed, a few thousand
    return Circuit(Mainboard.parse(text)).repair().print_time()


def main(argv: Sequence[str]) -> None:
    path = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    with path.open(encoding="utf-8") as handle:
        print(solve(handle.read()))


if __name__ == "__main__":
    main(sys.argv)
