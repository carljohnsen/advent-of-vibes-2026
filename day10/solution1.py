#!/usr/bin/env python3
"""Day 10: Icy Expanse — part 1 (one robot at a time).

Instructions go to a single robot, so each robot walks a shortest path from
its start to some shelter, one at a time; the cost of a region is the cost of
the best one-to-one robot/shelter pairing, and robots never have to dodge
each other (send the blocking robot onward first).  Robots move like rooks
one step at a time through paths and shelters only, so BFS from each robot
gives its distance to every shelter, and the pairing is solved exactly by a
bitmask DP over shelter subsets — at most twelve robots, so it is instant.
The answer is the product of the per-region minima.
"""
import sys
from collections import deque
from math import prod
from pathlib import Path

MOVES = ((0, 1), (0, -1), (1, 0), (-1, 0))
UNREACHABLE = 10**9  # sentinel cost, far above any real region


def read_regions(text: str) -> list[list[str]]:
    """Split the input into blank-line-separated regions."""
    return [block.splitlines() for block in text.split("\n\n") if block.strip()]


def distances(block: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    """BFS step counts from one robot's start to every reachable cell."""
    rows, cols = len(block), len(block[0])
    seen = {start}
    queue = deque([(start, 0)])
    dist: dict[tuple[int, int], int] = {}
    while queue:
        cell, cost = queue.popleft()
        dist[cell] = cost
        r, c = cell
        for dr, dc in MOVES:
            nxt = (r + dr, c + dc)
            if nxt in seen or not (0 <= nxt[0] < rows and 0 <= nxt[1] < cols):
                continue
            if block[nxt[0]][nxt[1]] != "#":
                seen.add(nxt)
                queue.append((nxt, cost + 1))
    return dist


def solve_region(block: list[str]) -> int:
    """Fewest single-robot instructions to park every robot in its own shelter."""
    robots = [(r, c) for r, row in enumerate(block) for c, ch in enumerate(row) if ch == "@"]
    shelters = [(r, c) for r, row in enumerate(block) for c, ch in enumerate(row) if ch == "S"]

    # cost[i][j]: steps for robot i to reach shelter j (UNREACHABLE if separated)
    cost = [[distances(block, robot).get(shelter, UNREACHABLE) for shelter in shelters] for robot in robots]

    # bitmask DP: assign robots 0..popcount(mask)-1 to the shelters in mask
    best: dict[int, int] = {0: 0}
    for mask in range(1 << len(robots)):
        if mask not in best:
            continue
        i = mask.bit_count()
        if i >= len(robots):
            continue
        for j in range(len(shelters)):
            if mask >> j & 1 == 0:
                nxt = mask | 1 << j
                value = best[mask] + cost[i][j]
                if value < best.get(nxt, UNREACHABLE):
                    best[nxt] = value
    return best[(1 << len(robots)) - 1]


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("input.txt")
    try:
        text = path.read_text()
    except OSError as error:
        sys.exit(f"cannot read {path}: {error}")
    answers = [solve_region(block) for block in read_regions(text)]
    print(", ".join(map(str, answers)), "product:", prod(answers))


if __name__ == "__main__":
    main()
