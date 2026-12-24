#!/usr/bin/env python3
"""Advent of Vibes -- Day 9, Part 2: Peaceful Parlor (full repair).

Every tile is either an obstruction ('#') or a trace, and Part 2 requires
that all traces form one single closed loop.  So we must choose a shape
for every damaged trace '.' such that the non-obstruction tiles form one
Hamiltonian cycle on the grid graph, consistent with the known shapes.

The solver is a depth-first search driven by constraint propagation.  Each
direction a trace could use is a bit (0 = up, 1 = right, 2 = down, 3 =
left), so a tile's state is a 4-bit mask:

  * ``alive[i]`` -- masks of directions a damaged trace could still use.
    A bit is cleared when it is off-board, hits an obstruction, or leads to
    a trace that does not link back.
  * ``conns[i]`` -- the fixed 2-bit mask of a resolved trace (known or
    deduced), or -1 while a damaged trace is still unresolved.

A damaged trace resolves when exactly two directions remain possible, or
when two known traces already link into it.  Resolving it clears the
mirror directions on neighbours that may no longer link to it and forces
the link-back on the neighbours it now points at; propagation runs to a
fixpoint.  The search then branches on the unresolved trace with the
fewest candidate shapes, cutting a branch as soon as it contradicts or
seals a loop that does not yet cover the whole board.  When every trace
is resolved the board is walked once; a walk covering every non-obstruction
tile is the single giant loop, and the answer is the sum of base print
time * position factor (1 + row + 1000 * column) over all traces.
"""
from __future__ import annotations

import sys
from collections import deque
from itertools import combinations
from math import comb

# Direction bits: bit 0 = up, 1 = right, 2 = down, 3 = left.
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)
OPP = (2, 3, 0, 1)

# Trace shape -> bitmask of the two directions it links to.
SHAPES = {"|": 0b0101, "-": 0b1010, "F": 0b0110, "7": 0b1100, "L": 0b0011, "J": 0b1001}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
SHAPE_OF = {mask: ch for ch, mask in SHAPES.items()}


class Contradiction(Exception):
    """Raised when propagation finds no consistent shape for a trace."""


def read_grid(path: str) -> list[str]:
    """Read the mainboard sketch, one row per line."""
    try:
        with open(path, encoding="utf-8") as fh:
            return [line.rstrip("\n") for line in fh if line.strip()]
    except OSError as exc:
        raise SystemExit(f"error: cannot read mainboard sketch {path!r}: {exc}") from exc


class Solver:
    def __init__(self, grid: list[str]):
        self.rows = len(grid)
        self.cols = len(grid[0])
        n = self.rows * self.cols
        self.n = n
        flat: list[str] = []
        for row in grid:
            flat.extend(row)
        self.g = flat
        cols = self.cols
        nbr: list[tuple[int, int, int, int]] = []
        for r in range(self.rows):
            base = r * cols
            for c in range(cols):
                up = base - cols + c if r else -1
                down = base + cols + c if r + 1 < self.rows else -1
                left = base + c - 1 if c else -1
                right = base + c + 1 if c + 1 < cols else -1
                nbr.append((up, right, down, left))
        self.nbr = nbr
        self.total = sum(1 for ch in flat if ch != "#")
        self.conns = [-1] * n  # fixed 2-bit mask, or -1 while unresolved
        self.alive = [0] * n  # possible-direction mask for unresolved traces
        self.damaged = [ch == "." for ch in flat]
        self.unresolved: set[int] = set()
        self.log: list[tuple] = []
        self._init()

    def _init(self) -> None:
        g, conns = self.g, self.conns
        for i, ch in enumerate(g):
            if ch in SHAPES:
                conns[i] = SHAPES[ch]
        for i, ch in enumerate(g):
            if ch != ".":
                continue
            self.unresolved.add(i)
            mask = 0
            for d, j in enumerate(self.nbr[i]):
                if j < 0 or g[j] == "#":
                    continue
                if g[j] in SHAPES:
                    if (conns[j] >> OPP[d]) & 1:
                        mask |= 1 << d
                else:
                    mask |= 1 << d
            self.alive[i] = mask

    def _forced(self, i: int) -> int:
        """Mask of directions known traces already link into cell i."""
        mask = 0
        for d, j in enumerate(self.nbr[i]):
            if j >= 0 and self.conns[j] >= 0 and (self.conns[j] >> OPP[d]) & 1:
                mask |= 1 << d
        return mask

    def _resolve(self, i: int, mask: int) -> None:
        """Fix trace i to link in exactly ``mask``; log every change."""
        self.conns[i] = mask
        self.unresolved.discard(i)
        self.log.append(("r", i, self.alive[i]))
        for d, j in enumerate(self.nbr[i]):
            if j < 0:
                continue
            if (mask >> d) & 1:
                cj = self.conns[j]
                if cj >= 0:
                    if not (cj >> OPP[d]) & 1:
                        raise Contradiction
                elif self.damaged[j] and not (self.alive[j] >> OPP[d]) & 1:
                    raise Contradiction
            elif self.damaged[j] and self.conns[j] < 0 and (self.alive[j] >> OPP[d]) & 1:
                self.alive[j] &= ~(1 << OPP[d])
                self.log.append(("s", j, 1 << OPP[d]))
                if self.alive[j].bit_count() < 2:
                    raise Contradiction

    def _propagate(self) -> None:
        queue = deque(self.unresolved)
        queued = set(queue)
        while queue:
            i = queue.popleft()
            queued.discard(i)
            if self.conns[i] >= 0:
                continue
            a = self.alive[i]
            if a.bit_count() < 2:
                raise Contradiction
            forced = self._forced(i)
            fc = forced.bit_count()
            if fc > 2:
                raise Contradiction
            if fc == 2:
                self._resolve(i, forced)
            elif a.bit_count() == 2:
                self._resolve(i, a)
            else:
                continue
            for j in self.nbr[i]:
                if j >= 0 and self.damaged[j] and self.conns[j] < 0 and j not in queued:
                    queue.append(j)
                    queued.add(j)

    def _undo(self, mark: int) -> None:
        log = self.log
        while len(log) > mark:
            op = log.pop()
            if op[0] == "r":
                _, i, old = op
                self.conns[i] = -1
                self.alive[i] = old
                self.unresolved.add(i)
            else:
                _, j, bit = op
                self.alive[j] |= bit

    def _candidates(self, i: int) -> list[int]:
        forced = self._forced(i)
        rest = self.alive[i] & ~forced
        need = 2 - forced.bit_count()
        bits = [1 << d for d in range(4) if (rest >> d) & 1]
        return [forced | sum(combo) for combo in combinations(bits, need)]

    def _pick(self) -> int:
        """Branch on the unresolved trace with the fewest candidate shapes."""
        best, best_key = -1, None
        for i in self.unresolved:
            forced = self._forced(i)
            key = comb((self.alive[i] & ~forced).bit_count(), 2 - forced.bit_count())
            if best_key is None or key < best_key:
                best, best_key = i, key
        return best

    def _sealed_loop(self) -> bool:
        """True if a resolved component closed into a loop that is too small."""
        conns, nbr, total = self.conns, self.nbr, self.total
        seen = bytearray(self.n)
        for start in range(self.n):
            if conns[start] < 0 or seen[start]:
                continue
            stack = [start]
            seen[start] = 1
            size = 0
            closed = True
            while stack:
                x = stack.pop()
                size += 1
                for d, j in enumerate(nbr[x]):
                    if not (conns[x] >> d) & 1:
                        continue
                    if j >= 0 and conns[j] >= 0 and (conns[j] >> OPP[d]) & 1:
                        if not seen[j]:
                            seen[j] = 1
                            stack.append(j)
                    else:
                        closed = False
            if size < total and closed:
                return True
        return False

    def _single_loop(self) -> list[int] | None:
        """All traces resolved: walk once; accept only a loop covering all."""
        start = next(i for i, ch in enumerate(self.g) if ch != "#")
        seen = bytearray(self.n)
        seen[start] = 1
        stack = [start]
        count = 0
        conns, nbr = self.conns, self.nbr
        while stack:
            x = stack.pop()
            count += 1
            for d, j in enumerate(nbr[x]):
                if (conns[x] >> d) & 1 and not seen[j]:
                    seen[j] = 1
                    stack.append(j)
        return self.conns if count == self.total else None

    def _dfs(self) -> list[int] | None:
        if not self.unresolved:
            return self._single_loop()
        i = self._pick()
        for mask in self._candidates(i):
            mark = len(self.log)
            try:
                self._resolve(i, mask)
                self._propagate()
            except Contradiction:
                self._undo(mark)
                continue
            if self._sealed_loop():
                self._undo(mark)
                continue
            result = self._dfs()
            if result is not None:
                return result
            self._undo(mark)
        return None

    def solve(self) -> list[int] | None:
        self._propagate()
        return self._dfs()


def render(grid: list[str], conns: list[int]) -> str:
    cols = len(grid[0])
    return "\n".join(
        "".join(
            "#" if grid[r][c] == "#" else SHAPE_OF[conns[r * cols + c]] for c in range(cols)
        )
        for r in range(len(grid))
    )


def print_time(conns: list[int], cols: int) -> int:
    return sum(
        COST[SHAPE_OF[mask]] * (1 + r + 1000 * c)
        for i, mask in enumerate(conns)
        if mask >= 0
        for r, c in (divmod(i, cols),)
    )


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    grid = read_grid(args[0] if args else "input.txt")
    conns = Solver(grid).solve()
    if conns is None:
        raise SystemExit("error: no single-loop repair exists for this mainboard")
    if "--board" in argv:
        print(render(grid, conns), file=sys.stderr)
    print(print_time(conns, len(grid[0])))
    return 0


def _entrypoint() -> int:
    """Run the solver on a big-stack thread; the DFS can nest very deep."""
    sys.setrecursionlimit(300000)
    import threading

    box: list[int] = []

    def run() -> None:
        box.append(main(sys.argv))

    threading.stack_size(768 * 1024 * 1024)
    worker = threading.Thread(target=run)
    worker.start()
    worker.join()
    return box[0] if box else 1


if __name__ == "__main__":
    raise SystemExit(_entrypoint())
