"""Day 6: Obscured Airfield.

The instruction manual describes a square ``n x n`` grid of lights wired to
their orthogonal neighbours, listed in a scrambled order.  Both parts are
answered from a single reconstruction of the grid.

Strategy
--------
Only four lights have exactly two wires: the corners.  Pick one corner ``A``,
let ``C`` be the corner opposite it (the far one), and ``B``/``D`` the two
corners beside ``A``.  In a grid, graph distance *is* Manhattan distance, so
three breadth-first searches are enough to place every light::

    span = n - 1 = d(A, C) // 2
    r    = (d(A, v) + d(B, v) - span) // 2
    c    = (d(A, v) + d(D, v) - span) // 2

Part 1 reads off the light sitting at ``(span // 2, span // 2)``.

Part 2 notes that this embedding is correct up to a flip/rotation, i.e. up to a
single scaled isometry of the plane.  Lights 1 and 2 pin that isometry down to
two candidates (rotation or reflection); light 3 selects the right one.  The
algebra is exact Gaussian arithmetic over ``fractions.Fraction``, so no floating
point ever enters the answer.
"""

from __future__ import annotations

import sys
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from fractions import Fraction
from pathlib import Path

# A position on the reconstructed lattice (row, column), or in the real world.
Cell = tuple[int, int]
# The same thing as an exact rational pair, ready for the orientation algebra.
Point = tuple[Fraction, Fraction]

# Where the manual says the real airfield puts lights 1, 2 and 3.
ANCHORS: dict[int, Cell] = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
QUERY = 2026


# --------------------------------------------------------------------------
# Part 1: unfold the instruction manual
# --------------------------------------------------------------------------


def parse_manual(text: str) -> dict[int, set[int]]:
    """Read ``id-neighbour,neighbour`` lines into an undirected adjacency map."""
    wires: dict[int, set[int]] = {}
    for line in text.splitlines():
        left, dash, right = line.partition("-")
        if not dash:
            continue
        try:
            light, *others = (int(left), *map(int, right.split(",")))
        except ValueError as malformed:
            raise ValueError(f"malformed manual line {line!r}") from malformed
        for other in others:
            wires.setdefault(light, set()).add(other)
            wires.setdefault(other, set()).add(light)
    return wires


def distances(wires: Mapping[int, set[int]], start: int) -> dict[int, int]:
    """Breadth-first search: graph distance from ``start`` to every light."""
    seen = {start: 0}
    queue = deque([start])
    while queue:
        here = queue.popleft()
        for neighbour in wires[here]:
            if neighbour not in seen:
                seen[neighbour] = seen[here] + 1
                queue.append(neighbour)
    return seen


def embed(wires: Mapping[int, set[int]]) -> dict[int, Cell]:
    """Place every light on the integer lattice using three corner searches."""
    corners = [light for light, links in wires.items() if len(links) == 2]
    if len(corners) != 4:
        raise ValueError(f"a square grid needs 4 corners, found {len(corners)}")

    a, *others = corners
    from_a = distances(wires, a)
    opposite = max(others, key=from_a.__getitem__)
    b, d = (light for light in others if light != opposite)

    from_b, from_d = distances(wires, b), distances(wires, d)
    span = from_a[opposite] // 2  # the side length, minus one

    grid = {
        light: (
            (from_a[light] + from_b[light] - span) // 2,
            (from_a[light] + from_d[light] - span) // 2,
        )
        for light in wires
    }
    check(wires, grid, span)
    return grid


def check(wires: Mapping[int, set[int]], grid: Mapping[int, Cell], span: int) -> None:
    """Prove the placement is the grid itself: bijective, and every wire a unit step.

    Being a bijection onto the cells and turning every wire into a unit step makes
    the manual a subgraph of the lattice; having exactly as many wires as the
    lattice has edges (``2 * side * (side - 1)``, i.e. ``4 * side * (side - 1)``
    incidences) makes them the same graph.
    """
    side = span + 1
    if sorted(grid.values()) != [(r, c) for r in range(side) for c in range(side)]:
        raise ValueError("lights do not tile the square exactly once")
    if sum(map(len, wires.values())) != 4 * side * (side - 1):
        raise ValueError("wire count does not match a square lattice")
    for light, links in wires.items():
        row, col = grid[light]
        for other in links:
            step = abs(grid[other][0] - row) + abs(grid[other][1] - col)
            if step != 1:
                raise ValueError(f"light {light} is wired to non-neighbour {other}")


def middle_light(wires: Mapping[int, set[int]]) -> int:
    """Part 1: the ID of the light exactly in the middle of the grid."""
    grid = embed(wires)
    span = max(max(r, c) for r, c in grid.values())
    (middle,) = [
        light for light, cell in grid.items() if cell == (span // 2, span // 2)
    ]
    return middle


# --------------------------------------------------------------------------
# Part 2: orient the unfolded grid
# --------------------------------------------------------------------------


def lift(cell: Cell) -> Point:
    """Lift integer coordinates into exact rationals."""
    return Fraction(cell[0]), Fraction(cell[1])


def add(left: Point, right: Point) -> Point:
    """Vector sum."""
    return left[0] + right[0], left[1] + right[1]


def sub(left: Point, right: Point) -> Point:
    """Vector difference."""
    return left[0] - right[0], left[1] - right[1]


def mul(left: Point, right: Point) -> Point:
    """Complex product -- composition of two scaled rotations."""
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def conj(z: Point) -> Point:
    """Complex conjugation -- reflection in the horizontal axis."""
    return z[0], -z[1]


def identity(z: Point) -> Point:
    """The orientation-preserving choice, spelled out for symmetry."""
    return z


def divide(z: Point, divisor: Point) -> Point:
    """Complex quotient ``z / divisor``."""
    product = mul(z, conj(divisor))
    squared = norm_squared(divisor)
    return product[0] / squared, product[1] / squared


def norm_squared(z: Point) -> Fraction:
    """Squared length of a vector."""
    return z[0] * z[0] + z[1] * z[1]


def orientation(known: Sequence[tuple[Point, Point]], flipped: bool) -> Point:
    """The scaling+rotation taking frame offsets onto real offsets.

    Two lights determine an isometry only up to a reflection; ``flipped``
    selects which of the two candidates is meant.
    """
    (frame1, real1), (frame2, real2) = known[:2]
    step = sub(frame2, frame1)
    return divide(sub(real2, real1), conj(step) if flipped else step)


def spin(twist: Point, flipped: bool) -> Callable[[Point], Point]:
    """Turn the ``orientation`` result into a map from frame offset to real offset."""
    reflect = conj if flipped else identity
    return lambda offset: mul(reflect(offset), twist)


def place(grid: Mapping[int, Cell], anchors: Mapping[int, Cell], query: int) -> Cell:
    """Part 2: coordinates of ``query`` once the anchor lights are pinned down."""
    frames = {light: lift(grid[light]) for light in anchors}
    reals = {light: lift(spot) for light, spot in anchors.items()}
    pairs = [(frames[light], reals[light]) for light in sorted(anchors)]
    pivot, at_pivot = pairs[0]

    for flipped in (False, True):
        move = spin(orientation(pairs, flipped), flipped)
        if all(add(at_pivot, move(sub(frame, pivot))) == real for frame, real in pairs):
            answer = add(at_pivot, move(sub(lift(grid[query]), pivot)))
            if answer[0].denominator != 1 or answer[1].denominator != 1:
                raise ValueError(f"orientation gives non-integer coordinates {answer}")
            return answer[0].numerator, answer[1].numerator
    raise ValueError("no orientation matches the three anchor lights")


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------


def solve(
    part: str, text: str, anchors: Mapping[int, Cell] = ANCHORS, query: int = QUERY
) -> str:
    """Solve one part of the day's puzzle and return its answer as text."""
    wires = parse_manual(text)
    if part == "part1":
        return str(middle_light(wires))
    if part == "part2":
        x, y = place(embed(wires), anchors, query)
        return f"{x},{y}"
    raise ValueError(f"unknown part {part!r}")


def main(argv: Sequence[str]) -> int:
    """``day06.py [part1|part2|both] [input-file]`` -> the answer(s) on stdout."""
    parts = [arg for arg in argv if arg.startswith("part")] or ["part1", "part2"]
    named = [arg for arg in argv if not arg.startswith("part") and arg != "both"]
    path = Path(named[0]) if named else Path("input.txt")

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"cannot read {path}: {error}", file=sys.stderr)
        return 1

    for part in parts:
        try:
            print(solve(part, text))
        except ValueError as unsolvable:
            print(f"{part}: {unsolvable}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
