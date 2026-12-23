# Day 12: Unfathomable Workshop — solution write-up

**Answer (part 1):** `955035694227354` → written to `output1.txt`
**Part 2:** `part2.txt` verbatim states *"There is no part 2"* — there is nothing to
compute; `output2.txt` records that fact.

## Files

| file | role |
|---|---|
| `day12.py` | pure-Python-3 (stdlib only) solver, CLI |
| `sample1.txt` | sample schematic extracted verbatim from `part1.txt` (rooms `T t 9 2`), expected answers 40 (0 expansions) and 19472200 (8 expansions) |
| `input.txt` | real input (36 room types, room size 19×19) |
| `output1.txt` | final answer |
| `output2.txt` | note that part 2 does not exist |

## The problem

Start from one recursive deployment of room `T`, perform **8 recursive expansions**,
then deploy every room in mundane mode. That yields a square of side
`n^(k+2) = 19^10 ≈ 6.1·10^12` (≈ 3.8·10^25 cells for the real input) — materialising
or BFS-ing it is impossible. We need the fewest up/down/left/right steps from any
open cell in the leftmost column to any open cell in the rightmost column.

## Idea: 4×4 side-to-side distance matrices, bottom-up

The final map is a *level-9 room of type T*, where a level-0 room is one mundane
5×5/19×19 room and a level-m room is the `n×n` template of sub-rooms at level m−1.
Every room type and level is summarised by one matrix:

```
d[type][a][b] = fewest steps from an opening on side a to an opening on side b
                inside one deployment of that room (min over both sides' openings)
```

with sides `W=0, E=1, N=2, S=3`.

* **Level 0** (one mundane room): exact BFS on the 19×19 cells between its wall
  openings, collapsed to 4×4.
* **Level m ≥ 1**: run Dijkstra on the room's `4·n²` sub-room *side ports*.
  - Inside a sub-room: port `a` → port `b` costs `d[type_{m-1}][a][b]`.
  - Across a shared wall between neighbouring sub-rooms: cost 1 step, present only
    when the two rooms actually have openings **at the same row/column** there.
  - Sources/targets: ports of sub-rooms lying on the room's outer side that
    genuinely have an opening there.
* **Answer**: `d[T][W][E]` at level `k+1 = 9`.

The wall-adjacency test ("do two level-m rooms have overlapping openings across
their shared wall?") is decided **recursively without ever building the opening
sets**: overlap at level m holds iff some pair of touching sub-rooms at level m−1
overlaps. Memoised on `(type, type, level)`, it is O(36²·9·19) overall.

## Why this is exact

The model computes shortest paths in the quotient graph of sub-room side ports.
Collapsing "any opening of a side" could in principle undercut the true answer by
picking different openings for entry vs. exit at each hop; here the model was
verified against ground truth at every checkable point:

* sample, 0 expansions (25×25 map): model = exact BFS = **40** (the number stated in the problem);
* sample, 1 and 2 expansions (125×125, 625×625): model = exact BFS = 222, 1168;
* sample, **8 expansions**: model = **19472200** = the answer stated in the problem (the exact 9.7M×9.7M map);
* real input, 0 and 1 expansions (361², 6859²): model = exact BFS = 1250, 38514;
* real input, every room has exactly one opening per side (the property the story
  asserts), which removes the min-over-openings ambiguity at the base level.

Reproduce: `python3 day12.py sample1.txt --selftest 19472200`.

## Complexity

Materialising nothing; state is 36 types × 10 levels × (16 distances + a Dijkstra
over 4·19² = 1444 nodes with ≈ 18k edges, run 4× per type per level):
≈ 1300 small Dijkstras plus O(36²·9) memoised overlap tests.

## Measured cost (real input, `input.txt`, 8 expansions)

| metric | value |
|---|---|
| wall clock (full process, `/usr/bin/time -v`) | **0.50 s** |
| peak RSS | **14.6 MiB** (14 624 kB) |
| sample selftest (incl. exact BFS up to 625²) | 0.008 s |

## Commands

```bash
python3 day12.py sample1.txt --selftest 19472200   # validation
python3 day12.py input.txt > output1.txt            # final answer: 955035694227354
```
