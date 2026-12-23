#!/usr/bin/env python3
"""Day 12: Unfathomable Workshop -- solver (pure Python 3, stdlib only).

The workshop is a recursive deployment of room ``T``: ``k`` recursive
expansions followed by deploying every room in mundane mode.  The final
map is a single ``n ** (k + 2)`` square (for both the example and the
real input ``n`` is the room size and ``k = 8``), far too large to
materialise.

Instead we summarise every room *type* at every *level* by a 4x4 matrix:

    d[type][a][b] = fewest steps between an opening on side ``a`` and an
                    opening on side ``b`` inside one deployment of that
                    room, minimised over the openings of both sides.

Sides are W=0, E=1, N=2, S=3.  A level-0 room is a single mundane room
and its matrix is exact BFS between its own wall openings.  A level-m
(m >= 1) deployment is the n x n grid of sub-rooms from the recursive
template, so its matrix is a Dijkstra over the 4 * n * n sub-room side
ports: an edge inside a sub-room between its sides costs its level-(m-1)
matrix entry, and two neighbouring sub-rooms are joined across a shared
wall (cost 1) exactly when their opening row/column sets intersect --
which is tested recursively with memoisation, never materialising the
sets.  The answer is ``d[T][W][E]`` at level ``k + 1``.
"""

from __future__ import annotations

import argparse
import re
import resource
import sys
import time
from collections import deque
from heapq import heappop, heappush

# Integer sentinel larger than any simple path in the map (all costs are ints).
INF = 10**30
# Side indices: W/E openings are indexed by row, N/S openings by column.
WEST, EAST, NORTH, SOUTH = 0, 1, 2, 3
DIRS = ((0, -1), (0, 1), (-1, 0), (1, 0))
ROOMS: dict[str, tuple[list[str], list[str]]] = {}
N = 0  # room size


def parse(text: str) -> dict[str, tuple[list[str], list[str]]]:
    """Return {name: (recursive_template, mundane_plan)}."""
    parts = re.split(r'Room "(.+?)":\s*\n', text)
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    for name, chunk in zip(parts[1::2], parts[2::2], strict=True):
        blocks = [b.splitlines() for b in re.split(r"\n\s*\n", chunk.strip()) if b.strip()]
        rooms[name] = (blocks[0], blocks[1])
    for name, (template, mundane) in rooms.items():
        n = len(template)
        assert len(mundane) == n and all(len(row) == n for row in template + mundane), name
        assert all(c in rooms for row in template for c in row), name
    return rooms


def openings(mundane: list[str]) -> tuple[set[int], set[int], set[int], set[int]]:
    """Opening rows (W, E) and opening columns (N, S) of a mundane room."""
    n = len(mundane)
    return (
        {r for r in range(n) if mundane[r][0] == "."},
        {r for r in range(n) if mundane[r][n - 1] == "."},
        {c for c in range(n) if mundane[0][c] == "."},
        {c for c in range(n) if mundane[n - 1][c] == "."},
    )


def level0_matrix(mundane: list[str]) -> list[list[int]]:
    """Exact 4x4 door-to-door distances inside one mundane room."""
    n = len(mundane)
    cells_per_side = [
        [(r, 0) for r in range(n) if mundane[r][0] == "."],
        [(r, n - 1) for r in range(n) if mundane[r][n - 1] == "."],
        [(0, c) for c in range(n) if mundane[0][c] == "."],
        [(n - 1, c) for c in range(n) if mundane[n - 1][c] == "."],
    ]

    def bfs(start: tuple[int, int]) -> dict[tuple[int, int], int]:
        dist = {start: 0}
        q: deque[tuple[int, int]] = deque([start])
        while q:
            pos = q.popleft()
            for dr, dc in DIRS:
                p = (pos[0] + dr, pos[1] + dc)
                if 0 <= p[0] < n and 0 <= p[1] < n and mundane[p[0]][p[1]] == "." and p not in dist:
                    dist[p] = dist[pos] + 1
                    q.append(p)
        return dist

    mat = [[INF] * 4 for _ in range(4)]
    for a in range(4):
        for start in cells_per_side[a]:
            dist = bfs(start)
            for b in range(4):
                for end in cells_per_side[b]:
                    v = dist.get(end, INF)
                    if v < mat[a][b]:
                        mat[a][b] = v
    return mat


class Workshop:
    """Distance matrices between room sides, for every room type and level."""

    def __init__(self, rooms: dict[str, tuple[list[str], list[str]]]) -> None:
        self.rooms = rooms
        self.n = len(next(iter(rooms.values()))[0])
        self.opens = {name: openings(mundane) for name, (_, mundane) in rooms.items()}
        self.d0 = {name: level0_matrix(mundane) for name, (_, mundane) in rooms.items()}
        self._conn: dict[tuple[int, str, str, int], bool] = {}
        self._open: dict[tuple[str, int, int], bool] = {}

    def connected(self, vertical: bool, left_above: str, right_below: str, level: int) -> bool:
        """Do two level-``level`` rooms touch through a shared wall?

        ``left_above`` is the west/north room, ``right_below`` its east/south
        neighbour; the two rooms' opening sets on the shared side overlap.
        """
        key = (vertical, left_above, right_below, level)
        got = self._conn.get(key)
        if got is None:
            side_out = SOUTH if vertical else EAST
            side_in = NORTH if vertical else WEST
            if level == 0:
                got = bool(self.opens[left_above][side_out] & self.opens[right_below][side_in])
            else:
                tx, ty, n = self.rooms[left_above][0], self.rooms[right_below][0], self.n
                if vertical:
                    got = any(self.connected(True, tx[n - 1][j], ty[0][j], level - 1) for j in range(n))
                else:
                    got = any(self.connected(False, tx[i][n - 1], ty[i][0], level - 1) for i in range(n))
            self._conn[key] = got
        return got

    def has_opening(self, name: str, side: int, level: int) -> bool:
        """Does a level-``level`` room of type ``name`` have any opening on ``side``?"""
        key = (name, side, level)
        got = self._open.get(key)
        if got is None:
            if level == 0:
                got = bool(self.opens[name][side])
            else:
                t, n = self.rooms[name][0], self.n
                cells = (
                    [t[i][0] for i in range(n)] if side == WEST
                    else [t[i][n - 1] for i in range(n)] if side == EAST
                    else [t[0][j] for j in range(n)] if side == NORTH
                    else [t[n - 1][j] for j in range(n)]
                )
                got = any(self.has_opening(c, side, level - 1) for c in cells)
            self._open[key] = got
        return got

    def ports(self, template: list[str], side: int, sublevel: int) -> list[int]:
        """Ports of sub-rooms lying on a room's outer side, that really have
        an opening there at the sub-room level."""
        n = self.n
        line = {WEST: ((i, 0) for i in range(n)), EAST: ((i, n - 1) for i in range(n)),
                NORTH: ((0, j) for j in range(n)), SOUTH: ((n - 1, j) for j in range(n))}[side]
        return [(i * n + j) * 4 + side for i, j in line if self.has_opening(template[i][j], side, sublevel)]

    def crossing(self, name: str, level: int, prev: dict[str, list[list[int]]]) -> list[list[int]]:
        """4x4 side-to-side distances for a level-``level`` room of type ``name``."""
        if level == 0:
            return self.d0[name]
        n = self.n
        template = self.rooms[name][0]

        def neighbours(u: int):
            idx, side = divmod(u, 4)
            i, j = divmod(idx, n)
            sub = template[i][j]
            for t in range(4):
                w = prev[sub][side][t]
                if t != side and w < INF:
                    yield idx * 4 + t, w
            if side == WEST and j > 0 and self.connected(False, template[i][j - 1], sub, level - 1):
                yield (i * n + j - 1) * 4 + EAST, 1
            if side == EAST and j + 1 < n and self.connected(False, sub, template[i][j + 1], level - 1):
                yield (i * n + j + 1) * 4 + WEST, 1
            if side == NORTH and i > 0 and self.connected(True, template[i - 1][j], sub, level - 1):
                yield ((i - 1) * n + j) * 4 + SOUTH, 1
            if side == SOUTH and i + 1 < n and self.connected(True, sub, template[i + 1][j], level - 1):
                yield ((i + 1) * n + j) * 4 + NORTH, 1

        def dijkstra(srcs: list[int]) -> list[int]:
            dist = [INF] * (4 * n * n)
            heap: list[tuple[int, int]] = []
            for u in srcs:
                dist[u] = 0
                heappush(heap, (0, u))
            while heap:
                gd, u = heappop(heap)
                if gd > dist[u]:
                    continue
                for v, w in neighbours(u):
                    if gd + w < dist[v]:
                        dist[v] = gd + w
                        heappush(heap, (gd + w, v))
            return dist

        entry = [self.ports(template, s, level - 1) for s in range(4)]
        mat = []
        for a in range(4):
            dist = dijkstra(entry[a])
            mat.append([min((dist[v] for v in entry[b]), default=INF) for b in range(4)])
        return mat

    def solve(self, root: str, expansions: int, progress: bool = False) -> int:
        """Fewest steps left-to-right after ``expansions`` recursive expansions."""
        level, mat = 0, dict(self.d0)
        while level < expansions + 1:
            level += 1
            mat = {name: self.crossing(name, level, mat) for name in self.rooms}
            if progress:
                print(f"level {level} done in {time.perf_counter() - _T0:.1f}s", file=sys.stderr)
        answer = mat[root][WEST][EAST]
        if answer >= INF:
            raise SystemExit(f"{root} unreachable left-to-right at level {level}")
        return answer


def expand_names(rooms, root: str, times: int) -> list[str]:
    """Recursive expansion of a single root room, ``times`` times."""
    n = len(rooms[root][0])
    names = rooms[root][0]
    for _ in range(times):
        names = ["".join(rooms[c][0][i] for c in row) for row in names for i in range(n)]
    return names


def deploy(rooms, names: list[str]) -> list[str]:
    """Deploy a square grid of room names in mundane mode."""
    n = len(rooms[names[0][0]][1])
    return ["".join(rooms[c][1][i] for c in row) for row in names for i in range(n)]


def shortest_across(grid: list[str]) -> int:
    """Exact BFS: any open cell in the leftmost column to the rightmost."""
    h, w = len(grid), len(grid[0])
    dist = [-1] * (h * w)
    q: deque[int] = deque()
    for r in range(h):
        if grid[r][0] == ".":
            dist[r * w] = 0
            q.append(r * w)
    while q:
        u = q.popleft()
        r, c = divmod(u, w)
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == "." and dist[p := nr * w + nc] < 0:
                dist[p] = dist[u] + 1
                if nc == w - 1:
                    return dist[p]
                q.append(p)
    raise SystemExit("no path across materialised map")


def read_text(path: str) -> str:
    """Read a file, exiting with a friendly message on failure."""
    try:
        with open(path) as f:
            return f.read()
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc}") from exc


def selftest(path: str, root: str, expansions: int, expected: int) -> None:
    """Cross-check the hierarchical model against exact BFS on small maps."""
    rooms = parse(read_text(path))
    ws = Workshop(rooms)
    mat = dict(ws.d0)
    level = 0
    for level in range(1, expansions + 2):
        mat = {name: ws.crossing(name, level, mat) for name in ws.rooms}
        if level <= 3:  # small enough to materialise: 25, 125, 625 for n=5
            exact = shortest_across(deploy(rooms, expand_names(rooms, root, level - 1)))
            model = mat[root][WEST][EAST]
            print(f"level {level}: model {model} / exact BFS {exact}")
            assert model == exact, f"model disagrees with exact BFS at level {level}"
    final = mat[root][WEST][EAST]
    print(f"level {level}: model {final} / problem states {expected}")
    assert final == expected, "model disagrees with the stated answer"


def main(argv: list[str]) -> None:
    global _T0
    ap = argparse.ArgumentParser(description="Solve Advent of Code Day 12.")
    ap.add_argument("file", nargs="?", default="input.txt")
    ap.add_argument("--root", default="T")
    ap.add_argument("--expansions", type=int, default=8)
    ap.add_argument("--selftest", type=int, metavar="EXPECTED", default=0)
    args = ap.parse_args(argv[1:])
    _T0 = time.perf_counter()

    if args.selftest:
        selftest(args.file, args.root, args.expansions, args.selftest)
        print(f"selftest passed in {time.perf_counter() - _T0:.3f}s")
        return

    rooms = parse(read_text(args.file))
    ws = Workshop(rooms)
    t0 = time.perf_counter()
    answer = ws.solve(args.root, args.expansions, progress=True)
    secs = time.perf_counter() - t0
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"solved in {secs:.3f}s, peak RSS {rss:.1f} MiB", file=sys.stderr)
    print(answer)


_T0 = time.perf_counter()

if __name__ == "__main__":
    main(sys.argv)
