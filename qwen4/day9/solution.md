# Day 9 — Peaceful Parlor (Solution)

Advent of Vibes 2026, Day 9. Two programs solve the two parts from the
mainboard-sketch puzzle. Both are pure standard-library Python 3 (no
third-party packages) and were validated against every sample in the
problem texts before being run on `input.txt`.

| file | role |
| --- | --- |
| `part1.py` | Part 1 — deduce as many damaged traces as possible, sum print time |
| `part2.py` | Part 2 — fully repair the board into one closed loop, sum print time |
| `samples/` | sample boards + expected outputs extracted from the problem texts |
| `output1.txt` / `output2.txt` | final answers for `input.txt` |

## The board

Each tile is one of:

- `#` obstruction — no trace may pass through or link to it.
- `.` damaged trace — shape unknown.
- `|` `-` `F` `7` `L` `J` — known traces. Each links to **exactly two**
  neighbours (`F` = down+right, `7` = down+left, `L` = up+right,
  `J` = up+left, `|` = up+down, `-` = left+right).

Links are mutual, and no trace may link off the board or to an
obstruction. The print time of a tile is `base * (1 + row + 1000*col)`
with base times `|`=2, `-`=3, `F`=5, `7`=7, `L`=11, `J`=13.

## Part 1 — local deduction

A damaged trace is forced when either:

1. **only two directions remain possible** — the other two are off-board,
   obstructed, or lead to a trace that does not link back — or
2. **two known traces already link into it**, fixing its shape.

`part1.py` iterates both rules to a fixpoint (`deduce`) and sums the
print time over every known/deduced trace (`print_time`). This reproduces
all three Part 1 samples exactly:

| sample | expected | got |
| --- | --- | --- |
| 6×6 example | 290521 | 290521 |
| 10×10 example | 1853455 | 1853455 |
| tiny `F-7 / |#| / L-J` | 50104 | 50104 |

The deduced boards also match the boards printed in the problem text,
cell for cell.

## Part 2 — one closed loop over every trace

Part 2 adds the global constraint that **all** traces form a single
closed loop, i.e. the non-`#` tiles must form one Hamiltonian cycle on the
grid graph, consistent with the known shapes.

`part2.py` is a depth-first search driven by constraint propagation. Each
direction is a bit (up/right/down/left = 0/1/2/3), so a tile's state is a
4-bit mask:

- `alive[i]` — directions a damaged trace could still use (a bit is cleared
  when off-board, obstructed, or leading to a trace that doesn't link back).
- `conns[i]` — the fixed 2-bit mask of a resolved trace, or `-1` while
  unresolved.

**Propagation** resolves a damaged trace when exactly two directions remain
possible or two known traces link into it. Resolving it clears the mirror
direction on neighbours that may no longer link to it and forces the
link-back on the neighbours it now points at; this runs to a fixpoint.

**Search** branches on the unresolved trace with the fewest candidate
shape-pairs. A branch is cut immediately when it (a) contradicts during
propagation, or (b) seals a component into a loop that does not yet cover
the whole board (`_sealed_loop` — such a loop can never grow, so a second
loop would be forced). An undo log makes backtracking cheap. When every
trace is resolved, `_single_loop` walks the board once and accepts only a
walk that covers every non-`#` tile.

The first (set/dict-based) implementation was far too slow on the 140×140
input — the search space left ~2000 ambiguous tiles in ~216 clusters. The
breakthrough was representing direction sets as **bitmasks over flat,
integer-indexed arrays** instead of Python sets of tuples, which cut the
per-node cost enough for the pruned DFS to converge in seconds.

Both Part 2 samples are reproduced exactly (board and time):

| sample | expected time | got | board |
| --- | --- | --- | --- |
| 6×6 example | 662985 | 662985 | matches |
| 10×10 example | 2663193 | 2663193 | matches |

## Results for `input.txt` (140×140, 580 obstructions)

| part | answer | file |
| --- | --- | --- |
| Part 1 | **7959231091** | `output1.txt` |
| Part 2 | **8720442845** | `output2.txt` |

The Part 2 board was re-verified independently of the solver: obstruction
positions preserved, every known trace preserved, every tile degree 2, all
links mutual and never hitting an obstruction or the edge, and a single walk
covering all 19020 trace tiles. Recomputing the print time from that board
gives the same 8720442845.

## Performance

Measured with `/usr/bin/time -v` on the full `input.txt` (Python 3.12.3):

| run | wall clock | user CPU | peak RSS |
| --- | --- | --- | --- |
| `part1.py input.txt` | 0.07 s | 0.07 s | 17492 KB ≈ 17.1 MiB |
| `part2.py input.txt` | 20.01 s | 19.92 s | 18512 KB ≈ 18.1 MiB |

Part 2's deep recursive DFS runs on a worker thread with a large *virtual*
stack (768 MiB reserved, pages touched only as needed), so resident memory
stays around 18 MiB despite the recursion depth. All shell commands were
bounded by a 5-minute timeout; neither part came close to it.