# Day 3: Foggy Forest — solution writeup

**Answers:** part 1 = **349** grid-aligned squares, part 2 = **1862** squares at any rotation.

Puzzle input: `input.txt`, a 141 × 141 map holding 1536 trees.

## Files

| file | role |
| --- | --- |
| `squares.py` | the whole algorithm: `trees_from`, `row_masks`, `count_aligned`, `count_any` |
| `part1.py` | `python3 part1.py [input] [output]` → prints the answer, files it in `output1.txt` |
| `part2.py` | same shape, `count_any` → `output2.txt` |
| `samples/part1/`, `samples/part2/` | every example map quoted in the puzzle text, as `<name>.grid` + `<name>.answer` |
| `test_squares.py` | validates the samples and cross-checks both counters against a brute-force oracle |
| `bench.py` | wall clock + peak memory measurement |
| `output1.txt`, `output2.txt` | final answers |

Standard-library-only Python 3.12 — no third-party imports anywhere.

## Parsing (`trees_from`)

A single comprehension yields the `frozenset` of `(row, column)` pairs where the
map has a `#`. Everything downstream works on that set: membership is a hash
lookup and iteration is in whatever order suits the counter.

## Part 1 — grid-aligned squares (`count_aligned`)

Two rows separated by `gap` bracket a square of that size exactly where both
rows carry trees in columns `c` and `c + gap`. So for every pair of rows, take
the columns they share and ask how many of them still have a partner `gap` to
the right.

Row bitsets make that question a single expression. Each row's trees are one
Python `int` with a bit per column, the shared columns are `m1 & m2`, and
`shared >> gap` slides the row's own gaps under it — so the count of squares
for that row pair is the popcount of `shared & (shared >> gap)`, which is
`int.bit_count()`:

```python
return sum(
    (shared & (shared >> gap)).bit_count()
    for index, top in enumerate(rows)
    for bottom in rows[index + 1:]
    if (gap := bottom - top) > 0 and (shared := masks[top] & masks[bottom]) > 0
)
```

141 rows means 9870 row pairs and four big-integer operations each — no per-tree
loop at all. The `gap` shift also handles the boundary for free: shifting past
the last column yields zero bits.

**Cost:** O(R² · W / 64) time for R occupied rows and W columns (here ≈ 10⁴ tiny
bignum ops), O(R) space.

## Part 2 — any rotation (`count_any`)

A square is pinned down by either of its diagonals: given diagonal `a → b`, the
other two corners are the diagonal's midpoint swung a quarter-turn to each side.
With `rise, run = b - a`, they are

```
left  = ((row_a + row_b - run) // 2, (col_a + col_b + rise) // 2)
right = ((row_a + row_b + run) // 2, (col_a + col_b - rise) // 2)
```

Sweeping every pair of trees as a diagonal therefore finds each square **twice**
(once per diagonal) and nothing else, so the answer is `diagonals // 2` — no
canonical ordering, no de-duplication set, no over-count bookkeeping.

The one nuisance is that a midpoint can land between grid points, which would
make `/ 2` lie. Rather than test parity on every pair, note that a square's
diagonal spans an even Manhattan distance, so its two ends always sit on the
same colour of the checkerboard the grid is painted in. Sweeping each colour
separately makes every midpoint whole by construction:

```python
for shade in (0, 1):
    points = sorted(tree for tree in trees if sum(tree) % 2 == shade)
    for index, (row_a, col_a) in enumerate(points):
        for row_b, col_b in points[index + 1:]:
            ...
            if left in trees and right in trees:
                diagonals += 1
```

That both drops two modulo operations per pair and halves the candidate pairs
(1 178 880 → 589 856), which measured **2.2× faster** than the parity-testing
version (36 ms vs 78 ms).

**Cost:** O(N²) time in N trees (here 589 856 diagonals, two set lookups for the
half that survives parity), O(N) space — the squares are counted, never stored.

## Correctness

`python3 -m unittest -v` — 4 tests, all pass:

- **18 sample maps**, every example from both puzzle texts, each compared with the
  count stated in the text: part 1 covers the four 1-square, four 2-square, the
  5-square lattice and the 30-square full 5 × 5; part 2 covers the four
  1-square (including the knight-move and 45° diamond rotations), both 6-square
  maps, the 5-square mixed map and the 196-square full 7 × 7.
- **`test_counts_match_oracle`** — 40 random maps (4 × 4 up to 8 × 8, densities
  0.2–0.8) checked against `brute_force_squares`, an independent reference that
  enumerates *side vectors* from each tree and de-duplicates squares explicitly as
  `frozenset`s of four corners. That is a different enumeration *and* a different
  de-duplication strategy from either solution, so an agreement is real evidence:
  `count_any` must equal the oracle's size and `count_aligned` the subset of the
  oracle's squares that occupy exactly two rows and two columns.
- **`test_empty_and_sparse_maps`** — empty map, no trees, single tree, two trees.

Both final answers were additionally reproduced by a third algorithm each before
being written out: side-vector enumeration with `// 4` for part 2 (1862 ✓), and
an explicit corner-pair scan for part 1 (349 ✓). Sanity check: 1862 ≥ 349, as
part 2 counts a superset.

## Performance

`python3 bench.py`, on the real 141 × 141 input (Python 3.12.3, 16-core Linux):

| | in-process, best of 30 | mean of 30 | peak Python heap | end-to-end process | peak RSS |
| --- | --- | --- | --- | --- | --- |
| part 1 `count_aligned` | **0.83 ms** | 0.87 ms | 13.5 KiB | 13.7 ms | 11.7 MiB |
| part 2 `count_any` | **53.9 ms** | 55.1 ms | 16.1 KiB | 66.0 ms | 11.7 MiB |

Peak RSS is `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss` for a bare
`python3 partN.py` run — 12 056 KiB and 11 996 KiB respectively under
`/usr/bin/time -v`, i.e. ~11.7 MiB, and the two files are identical in size
because that figure is almost entirely the interpreter itself (the traced Python
heap peaks at 16 KiB). The gap between in-process and end-to-end is interpreter
start-up (~13 ms) for part 1, which is then essentially all of its cost.

`tracemalloc` is deliberately started in its own pass (`peak_heap`) rather than
around the timed runs: it captures a traceback per allocation and inflates
tuple-heavy part 2 from ~54 ms to ~400 ms, which would have measured the
profiler instead of the solver.

## Checks

```
python3 -m unittest                       # 4 tests, OK
ruff check --select E,W,F,I,UP,B,A,SIM,C4 .   # All checks passed!
ruff format --check .                     # 5 files already formatted
python3 -m compileall -q .                # clean
```

The language-server probe reports 0 diagnostics for all five Python files. Its
Python server is silent-on-clean for files not open in an editor, so the same
files are also checked with `ruff` (a wide ruleset), `ruff format --check` and
`python3 -m compileall`, all of which pass without a peep.
