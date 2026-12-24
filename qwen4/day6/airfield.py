"""Day 6 -- Obscured Airfield: shared parsing and grid geometry.

The instruction manual describes a square grid of lights, each wired to its
orthogonally adjacent lights.  Connections are symmetric (``a-b`` and ``b-a``
mean the same thing) and each line only lists one side of every wire, so the
first step is to close the adjacency relation.

From the wiring alone we can reconstruct the grid's geometry:

* :func:`parse_manual` turns the manual into a symmetric adjacency map.
* :func:`grid_coordinates` assigns every light an ``(row, col)`` position.
  The assignment is unique only up to the eight symmetries of the square
  (rotations and reflections), which is all the information the wiring
  carries.  It works by picking a corner, walking to an adjacent corner, and
  recovering each light's coordinates from its BFS distance to those two
  corners: with corner ``A = (0, 0)`` and adjacent corner ``B = (0, s-1)``,

      dist_A(L) = r + c          dist_B(L) = r + (s - 1 - c)

  so ``r`` and ``c`` follow by simple arithmetic.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Mapping
from math import isqrt

Coord = tuple[int, int]
Matrix = tuple[int, int, int, int]

# The eight symmetries of the square (the dihedral group D4), each given as a
# matrix ``(a, b, c, d)`` acting on ``(row, col)`` via ``(ar + bc, cr + dd)``.
# Used to align the reconstructed grid with the world coordinates fixed by
# lights 1, 2 and 3.
D4: list[Matrix] = [
    (1, 0, 0, 1),    # identity
    (-1, 0, 0, -1),  # rotation 180
    (0, 1, 1, 0),    # reflect across the main diagonal (transpose)
    (0, -1, -1, 0),  # reflect across the anti-diagonal
    (1, 0, 0, -1),   # reflect across the vertical axis
    (-1, 0, 0, 1),   # reflect across the horizontal axis
    (0, -1, 1, 0),   # rotation 270 (clockwise)
    (0, 1, -1, 0),   # rotation 90 (clockwise)
]


def _apply(matrix: Matrix, coord: Coord) -> Coord:
    """Apply a D4 matrix to ``coord``: ``(r, c) -> (ar + bc, cr + dd)``."""
    a, b, c, d = matrix
    row, col = coord
    return (a * row + b * col, c * row + d * col)


def _to_int(token: str, line: str) -> int:
    """Parse a light ID, raising a clear error for malformed input."""
    try:
        return int(token)
    except ValueError as exc:
        raise ValueError(f"malformed light ID {token!r} in {line!r}") from exc


def parse_manual(lines: Iterable[str]) -> dict[int, set[int]]:
    """Parse the instruction manual into a symmetric adjacency map.

    Each non-empty line has the form ``ID-a,b,c`` meaning light ``ID`` is
    wired to lights ``a``, ``b`` and ``c``.  Returns a dict mapping every
    light to the set of lights it is directly connected to.
    """
    adjacency: dict[int, set[int]] = {}
    for line in lines:
        line = line.strip()
        if not line:
            continue
        head, rest = line.split("-", 1)
        source = _to_int(head, line)
        neighbours = {_to_int(token, line) for token in rest.split(",") if token}
        adjacency.setdefault(source, set()).update(neighbours)
        for neighbour in neighbours:
            adjacency.setdefault(neighbour, set()).add(source)
    return adjacency


def _bfs_distances(
    adjacency: Mapping[int, set[int]], start: int
) -> dict[int, int]:
    """Breadth-first search distances (in wire hops) from ``start``."""
    distances = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbour in adjacency[light]:
            if neighbour not in distances:
                distances[neighbour] = distances[light] + 1
                queue.append(neighbour)
    return distances


def grid_coordinates(
    adjacency: dict[int, set[int]],
) -> tuple[dict[int, Coord], int]:
    """Assign ``(row, col)`` coordinates to every light, plus the side length.

    The result is valid up to the symmetries of the square: any two adjacent
    lights differ by exactly one in a single coordinate, and the coordinates
    form a contiguous ``side x side`` block.
    """
    num_lights = len(adjacency)
    side = isqrt(num_lights)
    if side * side != num_lights:
        raise ValueError(f"{num_lights} lights do not form a square grid")

    # Corners are the only lights with exactly two wires.
    corners = [light for light, wires in adjacency.items() if len(wires) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corners, found {len(corners)}")

    # Pick a corner A, then an adjacent corner B (distance side-1, not the
    # opposite corner which sits at distance 2*(side-1)).
    corner_a = corners[0]
    dist_a = _bfs_distances(adjacency, corner_a)
    corner_b = next(
        light
        for light in corners
        if light != corner_a and dist_a[light] == side - 1
    )
    dist_b = _bfs_distances(adjacency, corner_b)

    # dist_a = r + c and dist_b = r + (side - 1 - c); solve for r and c.
    offset = side - 1
    coordinates = {
        light: (
            (dist_a[light] + dist_b[light] - offset) // 2,
            (dist_a[light] - dist_b[light] + offset) // 2,
        )
        for light in adjacency
    }
    return coordinates, side


def centre_light(adjacency: dict[int, set[int]]) -> int:
    """Return the ID of the light exactly in the middle of the grid (Part 1)."""
    coordinates, side = grid_coordinates(adjacency)
    centre: Coord = ((side - 1) // 2, (side - 1) // 2)
    for light, coord in coordinates.items():
        if coord == centre:
            return light
    raise ValueError("centre of the grid was not found")  # pragma: no cover


def orient_and_locate(
    adjacency: dict[int, set[int]],
    anchors: Mapping[int, Coord],
    target: int,
) -> Coord:
    """Return the world coordinates of ``target`` (Part 2).

    ``anchors`` maps light IDs 1, 2 and 3 to their required world positions.
    Each of the eight square symmetries is tried; the one that lines up all
    three anchor lights (after a translation) fixes the orientation, and the
    target's world position follows from it.
    """
    coordinates, _ = grid_coordinates(adjacency)
    anchor_ids = list(anchors)
    if len(anchor_ids) != 3:
        raise ValueError("exactly three anchor lights are required")
    first, second, third = anchor_ids

    for matrix in D4:
        placed_first = _apply(matrix, coordinates[first])
        shift = (
            anchors[first][0] - placed_first[0],
            anchors[first][1] - placed_first[1],
        )
        placed_second = _apply(matrix, coordinates[second])
        placed_third = _apply(matrix, coordinates[third])
        aligned = (
            (placed_second[0] + shift[0], placed_second[1] + shift[1])
            == anchors[second]
            and (placed_third[0] + shift[0], placed_third[1] + shift[1])
            == anchors[third]
        )
        if aligned:
            placed_target = _apply(matrix, coordinates[target])
            return (placed_target[0] + shift[0], placed_target[1] + shift[1])

    raise ValueError("no orientation lines up the anchor lights")  # pragma: no cover
