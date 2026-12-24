#!/usr/bin/env python3
"""Day 10: Icy Expanse - Part 1.

Each robot moves independently, so the fewest instructions for a region is a
minimum-cost assignment of robots to shelters, where the cost of a pair is the
BFS shortest-path distance on non-crystal tiles. The assignment is solved with
a bitmask DP (region robot counts are small). Regions are multiplied together.

Usage: python3 part1.py [input-file]   (default: input.txt)
"""
from __future__ import annotations

import sys
from collections import deque
from pathlib import Path

INF = 1 << 60  # "unreachable" sentinel; keeps all arithmetic integral
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def read_regions(path: Path) -> list[list[str]]:
    """Split the puzzle input into regions separated by blank lines."""
    text = path.read_text()
    return [block.split("\n") for block in text.strip().split("\n\n") if block.strip()]


def shortest_distances(grid: list[str], start: int) -> dict[int, int]:
    """BFS over non-crystal tiles from a flat tile index."""
    height, width = len(grid), len(grid[0])
    dist = {start: 0}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        row, col = divmod(tile, width)
        for dr, dc in DIRS:
            nr, nc = row + dr, col + dc
            if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != "#":
                nxt = nr * width + nc
                if nxt not in dist:
                    dist[nxt] = dist[tile] + 1
                    queue.append(nxt)
    return dist


def region_answer(grid: list[str]) -> int:
    """Fewest instructions to seat every robot of one region in a shelter."""
    height, width = len(grid), len(grid[0])
    robots = [r * width + c for r in range(height) for c in range(width) if grid[r][c] == "@"]
    shelters = [r * width + c for r in range(height) for c in range(width) if grid[r][c] == "S"]
    k = len(robots)
    cost = [
        [shortest_distances(grid, robot).get(shelter, INF) for shelter in shelters]
        for robot in robots
    ]
    # Minimum-cost perfect matching: dp[mask] = cheapest way to assign the
    # first popcount(mask) robots to exactly the shelters in mask.
    dp = [INF] * (1 << k)
    dp[0] = 0
    for mask in range(1 << k):
        best = dp[mask]
        if best == INF:
            continue
        robot = bin(mask).count("1")
        for shelter in range(k):
            if not mask >> shelter & 1:
                nxt = mask | 1 << shelter
                candidate = best + cost[robot][shelter]
                if candidate < dp[nxt]:
                    dp[nxt] = candidate
    answer = dp[(1 << k) - 1]
    if answer >= INF:
        raise ValueError("some robot cannot reach any shelter")
    return answer


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    product = 1
    for grid in read_regions(path):
        product *= region_answer(grid)
    print(product)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
