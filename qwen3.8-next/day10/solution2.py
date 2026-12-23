#!/usr/bin/env python3
"""Day 10: Icy Expanse — part 2 (broadcast mode).

One shared instruction stream drives every robot in a region at once, so the
state is the joint position of all robots and a plain BFS explodes on the big
regions (region 1 alone has twelve robots).  The exploitable structure:

* A robot can never leave its connected component of walkable cells, and the
  puzzle gives every robot its own component — one small automaton per robot
  (state = its cell, accepting = the shelter).
* For any two robots, a backward BFS over their pairwise product automaton
  yields the exact minimum number of broadcast instructions needed to put
  that pair into their two shelters from any pair of cells.
* A pair lower-bound is admissible for the full problem: a word that parks
  all robots also parks any pair.  Taking the maximum over all pairs (and
  single robots) gives a consistent heuristic, so A* over the joint state is
  optimal and stays focused.  Where the answer really matters — twelve
  robots — the pair tables are 17x17 and the search visits a few thousand
  states.  For two robots the pair distance is exact, so A* only walks the
  optimal path itself.

solve_region returns the optimal instruction word; __main__ prints each
region's word length and their product.
"""
import heapq
import sys
from array import array
from collections import deque
from itertools import combinations
from math import prod
from pathlib import Path

MOVES = ((0, 1), (0, -1), (1, 0), (-1, 0))  # R L D U, any fixed order

Point = tuple[int, int]
Gadget = tuple[list[tuple[int, ...]], int, int]  # move table, start cell, shelter


def read_regions(text: str) -> list[list[str]]:
    """Split the input into blank-line-separated regions."""
    return [block.splitlines() for block in text.split("\n\n") if block.strip()]


def gadgets(block: list[str]) -> list[Gadget]:
    """One small automaton per robot: its component's cells plus move table.

    A move that hits a wall (or another component's cells) leaves the robot
    in place, and every component holds exactly one robot.
    """
    walkable = {(r, c) for r, row in enumerate(block) for c, ch in enumerate(row) if ch != "#"}
    result: list[Gadget] = []
    unseen = set(walkable)
    while unseen:
        root = unseen.pop()
        cells = {root}
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for dr, dc in MOVES:
                v = (u[0] + dr, u[1] + dc)
                if v in unseen:
                    unseen.remove(v)
                    cells.add(v)
                    queue.append(v)
        crew = [c for c in cells if block[c[0]][c[1]] == "@"]
        if not crew:
            continue
        assert len(crew) == 1, "regions with several robots in one component are not expected"
        cells_sorted = sorted(cells)
        index = {cell: i for i, cell in enumerate(cells_sorted)}
        table = [tuple(index.get((c[0] + dr, c[1] + dc), i) for i, c in enumerate(cells_sorted)) for dr, dc in MOVES]
        result.append((table, index[crew[0]], index[next(c for c in cells if block[c[0]][c[1]] == "S")]))
    return result


def predecessors(table: list[tuple[int, ...]]) -> list[list[list[int]]]:
    """For each move and target cell, the cells that move into it."""
    return [_bucket(move) for move in table]


def _bucket(move: tuple[int, ...]) -> list[list[int]]:
    buckets: list[list[int]] = [[] for _ in move]
    for source, target in enumerate(move):
        buckets[target].append(source)
    return buckets


def pair_distances(a: Gadget, b: Gadget | None = None) -> array[int]:
    """Exact steps for the (shared) shelter of one robot, or for a pair.

    Backward BFS from the accepting state over the product of the gadgets:
    entry i*len(b)+j is the fewest broadcast instructions that land robot a
    (from cell i) and robot b (from cell j) in their shelters simultaneously;
    -1 marks pairs from which that can never happen.  With b=None the table
    is just the single-robot distance to the shelter.
    """
    table_a, _, goal_a = a
    if b is None:
        size = len(table_a[0])
        dist = array("h", [-1]) * size
        dist[goal_a] = 0
        queue = deque([goal_a])
        rev_a = predecessors(table_a)
        while queue:
            u = queue.popleft()
            for sources in rev_a:
                for v in sources[u]:
                    if dist[v] < 0:
                        dist[v] = dist[u] + 1
                        queue.append(v)
        return dist
    table_b, _, goal_b = b
    size_b = len(table_b[0])
    rev_a = predecessors(table_a)
    rev_b = predecessors(table_b)
    dist = array("h", [-1]) * (len(table_a[0]) * size_b)
    start = goal_a * size_b + goal_b
    dist[start] = 0
    queue = deque([start])
    while queue:
        u = queue.popleft()
        i, j = divmod(u, size_b)
        for move_a, move_b in zip(rev_a, rev_b, strict=True):
            for i2 in move_a[i]:
                base = i2 * size_b
                for j2 in move_b[j]:
                    v = base + j2
                    if dist[v] < 0:
                        dist[v] = dist[u] + 1
                        queue.append(v)
    return dist


def reconstruct(parent: dict[tuple[int, ...], tuple[tuple[int, ...], int]], goal: tuple[int, ...]) -> list[int]:
    """Walk parent pointers back to the start to recover the instruction word."""
    word: list[int] = []
    state = goal
    while state in parent:
        state, move = parent[state]
        word.append(move)
    word.reverse()
    return word


def solve_region(block: list[str]) -> list[int]:
    """Optimal broadcast word for one region, as move indices."""
    autos = gadgets(block)
    size = [len(aut[0][0]) for aut in autos]
    tables = [[aut[0][m] for aut in autos] for m in range(4)]
    pairs = []
    for i, j in combinations(range(len(autos)), 2):
        pairs.append((i, j, pair_distances(autos[i], autos[j])))
    singles = [pair_distances(aut) for aut in autos] if not pairs else []

    def heuristic(positions: tuple[int, ...]) -> int | None:
        """Max of the exact pair distances; None if the state is dead."""
        if pairs:
            bound = 0
            for i, j, dist in pairs:
                d = dist[positions[i] * size[j] + positions[j]]
                if d < 0:
                    return None
                bound = max(bound, d)
        else:
            bound = max(singles[i][positions[i]] for i in range(len(autos)))
            if bound < 0:
                return None
        return bound

    start = tuple(aut[1] for aut in autos)
    bound = heuristic(start)
    assert bound is not None, "shelters are unreachable even pairwise"
    heap: list[tuple[int, int, tuple[int, ...]]] = [(bound, 0, start)]
    best = {start: 0}
    parent: dict[tuple[int, ...], tuple[tuple[int, ...], int]] = {}
    while heap:
        _, cost, positions = heapq.heappop(heap)
        if cost != best[positions]:
            continue
        next_cost = cost + 1
        for move, table in enumerate(tables):
            nxt = tuple(table[i][positions[i]] for i in range(len(autos)))
            if next_cost >= best.get(nxt, 1 << 30):
                continue
            bound = heuristic(nxt)
            if bound is None:
                continue
            parent[nxt] = (positions, move)
            if bound == 0:  # all robots on shelters — optimal by consistency
                return reconstruct(parent, nxt)
            best[nxt] = next_cost
            heapq.heappush(heap, (next_cost + bound, next_cost, nxt))
    raise AssertionError("the robots cannot all reach their shelters")


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("input.txt")
    try:
        text = path.read_text()
    except OSError as error:
        sys.exit(f"cannot read {path}: {error}")
    answers = [len(solve_region(block)) for block in read_regions(text)]
    print(", ".join(map(str, answers)), "product:", prod(answers))


if __name__ == "__main__":
    main()
