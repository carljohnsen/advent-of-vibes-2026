# Day 10: Icy Expanse — Solution

## Problem summary

The input holds several regions (grids separated by blank lines) of paths (`.`),
crystals (`#`), robots (`@`), and shelters (`S`). Each region has exactly as many
robots as shelters. Robots may only stand on paths or shelters, and no two robots
may ever share a tile.

- **Part 1:** each robot may be sent individual instructions; find the fewest
  total instructions to seat every robot in its own shelter, per region. Answer =
  product over regions.
- **Part 2:** *broadcast mode* — every instruction goes to **all** robots at once;
  each robot follows it if the tile ahead is free, otherwise it stays put (even if
  standing in a shelter). Find the fewest instructions until all robots sit in
  shelters simultaneously. Answer = product over regions.

## Files

| File | Purpose |
| --- | --- |
| `part1.py` | Part 1 solver (`python3 part1.py [input-file]`, default `input.txt`) |
| `part2.py` | Part 2 solver (same CLI) |
| `samples/sample.txt` | The three example regions from the problem texts |
| `samples/expected_part1.txt` | `48384` (= 28 · 36 · 48, from part 1 text) |
| `samples/expected_part2.txt` | `11424` (= 21 · 16 · 34, from part 2 text) |
| `output1.txt` | Part 1 answer on the real input |
| `output2.txt` | Part 2 answer on the real input |
| `timing1.txt`, `timing2.txt` | `/usr/bin/time -v` output backing the measurements below |

## Part 1 approach

Since robots move independently, the minimum total is a **minimum-cost perfect
matching** between robots and shelters:

1. Parse each region; collect robot and shelter tile indices (`r * width + c`).
2. BFS from each robot over non-crystal tiles → shortest distance to every shelter.
3. Solve the assignment with a **bitmask DP** (region robot counts are small, ≤ 12):
   `dp[mask]` = cheapest way to seat the first `popcount(mask)` robots on exactly
   the shelters in `mask`.
4. Multiply the five region answers.

The example's region answers (28, 36, 48) reproduce exactly, confirming that the
intended model is plain assignment (moves can be sequenced without extra cost).

**Validation:** `python3 part1.py samples/sample.txt` → `48384` ✓

**Real input** (`input.txt`, 5 regions with 4/12/5/3/2 robots):
per-region answers `[52, 100, 76, 120, 828]` → **`39267072000`** (in `output1.txt`).

## Part 2 approach

In broadcast mode every robot's motion is a deterministic function of the shared
instruction sequence, so the search state is the **joint position of all robots**
(a tuple of tile indices). A transition applies one of `{U, D, L, R}` to every
robot: each moves to the adjacent tile if it is not a crystal or off-grid, else
stays. A transition is rejected if two robots would land on the same tile.

Plain breadth-first search over this state space is correct but explodes: the
12-robot region's state count roughly doubles per instruction (~2× per depth),
reaching tens of millions of states — measured at **2 min 29 s and 9.4 GB** peak
RSS for the whole input.

The shipped solver replaces BFS with **A\*** using an admissible, consistent
heuristic:

- `dist[tile]` = shortest distance from each tile to the *nearest* shelter, via
  one multi-source BFS from all shelters.
- `h(state) = max(dist[tile] for tile in state)` — every robot advances at most
  one tile per instruction, so the worst-placed robot needs at least `h` more
  instructions. Because a single instruction changes each `dist` value by at most
  1, `h` is consistent, so the first goal popped from the heap is optimal.

This collapsed the 12-robot region from ~125 s / 9.2 GB to **0.2 s / a few MB**
(≈ 40 k expansions instead of tens of millions of states), with identical answers.

Preconditions checked by the solver: every robot's tile must reach a shelter
(otherwise it raises `ValueError`); all mazes in the input are fully connected, so
`h` is defined on every reachable state.

**Validation:** `python3 part2.py samples/sample.txt` → `11424` ✓ (21 · 16 · 34),
and the A\* results match the plain-BFS results region-for-region on the real input.

**Real input:** per-region answers `[29, 24, 35, 67, 553]` → **`902562360`**
(in `output2.txt`).

## Measurements

Measured with `/usr/bin/time -v`, shell commands bounded by `timeout 300`
(requirement: 5-minute cap). Pure CPython 3, standard library only.

| Run | Wall clock | Peak RSS |
| --- | --- | --- |
| `part1.py` on `input.txt` | 0.01 s | 12,044 KB (~12 MB) |
| `part2.py` (A\*) on `input.txt` | 0.71 s | 37,044 KB (~36 MB) |
| *baseline:* plain BFS for part 2 | 2 min 28.6 s | 9,442,300 KB (~9.2 GB) |

Per-region timing of the final part 2 solver: 0.01 s / 0.20 s / 0.08 s / 0.09 s /
0.29 s (regions 0–4).

## Quality checks

- Language-server diagnostics on `part1.py` and `part2.py`: **0 errors, 0
  warnings** (clean).
- Both solvers verified against the problem-text samples before running on the
  real input; all shell commands were run with a timeout.