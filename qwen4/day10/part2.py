#!/usr/bin/env python3
"""Day 10: Icy Expanse - Part 2.

Broadcast mode: every robot in a region receives the same instruction and
follows it whenever the tile ahead is free (otherwise it stays put, even in
a shelter). A* over the joint position of all robots finds the shortest
instruction sequence that seats every robot in its own shelter at the same
time; no two robots may share a tile. Regions are multiplied together.

The admissible, consistent heuristic is the largest single-robot distance to
the nearest shelter (multi-source BFS): each robot advances at most one tile
per instruction, so at least that many instructions remain for the
worst-placed robot.

Usage: python3 part2.py [input-file]   (default: input.txt)
"""
from __future__ import annotations

import heapq
import sys
from collections import deque
from pathlib import Path

INF = 1 << 60  # "unreachable" sentinel; keeps all arithmetic integral
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def read_regions(path: Path) -> list[list[str]]:
    """Split the puzzle input into regions separated by blank lines."""
    text = path.read_text()
    return [block.split("\n") for block in text.strip().split("\n\n") if block.strip()]


def build_moves(grid: list[str]) -> list[list[int]]:
    """moves[d][tile] = tile reached via direction d, or the tile itself if blocked."""
    height, width = len(grid), len(grid[0])
    moves: list[list[int]] = []
    for dr, dc in DIRS:
        table: list[int] = []
        for r in range(height):
            for c in range(width):
                nr, nc = r + dr, c + dc
                if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != "#":
                    table.append(nr * width + nc)
                else:
                    table.append(r * width + c)
        moves.append(table)
    return moves


def nearest_shelter_distances(moves: list[list[int]], shelters: frozenset[int]) -> dict[int, int]:
    """Multi-source BFS: distance from every tile to the closest shelter."""
    dist = dict.fromkeys(shelters, 0)
    queue = deque(shelters)
    while queue:
        tile = queue.popleft()
        for move in moves:
            nxt = move[tile]
            if nxt != tile and nxt not in dist:
                dist[nxt] = dist[tile] + 1
                queue.append(nxt)
    return dist


def region_answer(grid: list[str]) -> int:
    """Fewest broadcast instructions to seat every robot of one region."""
    height, width = len(grid), len(grid[0])
    moves = build_moves(grid)
    robots = tuple(
        r * width + c
        for r in range(height)
        for c in range(width)
        if grid[r][c] == "@"
    )
    shelters = frozenset(
        r * width + c
        for r in range(height)
        for c in range(width)
        if grid[r][c] == "S"
    )
    dist = nearest_shelter_distances(moves, shelters)
    if any(tile not in dist for tile in robots):
        raise ValueError("some robot cannot reach any shelter")
    k = len(robots)

    # A* over joint robot positions; entries are (f, g, state).
    heap = [(max(dist[tile] for tile in robots), 0, robots)]
    best = {robots: 0}
    while heap:
        _, g, state = heapq.heappop(heap)
        if best.get(state, INF) < g:
            continue  # stale heap entry, already improved
        if all(tile in shelters for tile in state):
            return g
        for move in moves:
            joint = tuple(move[tile] for tile in state)
            nxt_g = g + 1
            if len(set(joint)) != k or best.get(joint, INF) <= nxt_g:
                continue  # robots may not share a tile; skip worse/duplicate
            best[joint] = nxt_g
            heapq.heappush(
                heap, (nxt_g + max(dist[tile] for tile in joint), nxt_g, joint)
            )
    raise ValueError("no instruction sequence seats every robot")


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    product = 1
    for grid in read_regions(path):
        product *= region_answer(grid)
    print(product)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
