# Day 9 — Peaceful Parlor (soft-serve mainboards)

Both problems are solved in plain Python 3 (stdlib only) on the 140×140 board in
`input.txt`.

| part | answer (in `output1.txt` / `output2.txt`) | wall clock | peak RSS |
| --- | --- | --- | --- |
| 1 | `7959231091` | 0.19 s | 14.1 MB |
| 2 | `8720442845` | 8.24 s | 21.0 MB |

Measured with `/usr/bin/time -v python3 partN.py input.txt` on Python 3.12.3
(Linux x86-64). Part 2 explores 52 888 search states.

## Files

| file | what it is |
| --- | --- |
| `mainboard.py` | the shared model: tiles, connections, deduction, print cost |
| `part1.py` | part 1: `python3 part1.py [input.txt]` |
| `part2.py` | part 2: `python3 part2.py [input.txt]` |
| `examples.py` | the sample boards of the puzzle text with their known print times |
| `test_day9.py` | runs every sample through both solvers (`python3 test_day9.py` or `pytest -q test_day9.py`) |
| `output1.txt`, `output2.txt` | the answers for `input.txt` |

## The shared model (`mainboard.py`)

A board is a grid of tiles: `#` obstruction, `.` damaged trace (shape still
unknown), and `|`, `-`, `F`, `7`, `L`, `J` traces whose shape is known. A trace
connects in exactly two directions (`|`=U+D, `-`=L+R, `F`=D+R, `7`=D+L,
`L`=U+R, `J`=U+L), and a connection between neighbours exists only when *both*
tiles ask for it. A tile hanging off the edge therefore never connects outwards,
so the edge of the board is modelled exactly like an obstruction
(`Mainboard.tile_neighbour` returns `#` outside the grid).

The print time of a shape is its base cost — `|` 2, `-` 3, `F` 5, `7` 7, `L` 11,
`J` 13 — multiplied by its position factor `1 + row + 1000 * col`
(`Mainboard.print_time`).

For a damaged cell, `shapes_possible_at` collects the shapes still possible:

* *open* sides — the neighbour is in bounds, is not an obstruction, and is either
  damaged or points back at this cell;
* *forced* sides — an intact neighbour already points at this cell, so the shape
  must include it.

## Part 1 — deduce what is forced

A damaged trace is settled when only one shape survives: when exactly two sides
are open, or when exactly two are already forced on it. Applying that repeatedly
(a trace settled in one round forces its neighbours) is a fixpoint, implemented
in `Mainboard.deduce`. `solve` parses, deduces, and sums the print time of every
trace whose shape is then known; a cell with no possible shape is reported
loudly rather than ignored.

On `input.txt` the board starts with 13 241 damaged traces; local deduction
settles 11 247 of them and leaves 1 994, scattered over 216 islands of damaged
traces (111 islands are just 4 cells, the largest is 62). Summing the print time
of the 17 026 traces then known gives **7 959 231 091**.

## Part 2 — one single circuit

Part 2 fills the remaining 1 994 cells so that the whole board is one closed
circuit. Enumerating the routings of each island separately is hopeless (a
62-cell island with 46 stubs has more than 10⁵ local routings and its stub
pairings alone number in the 10⁴³), so the single-circuit rule is used *during*
the search instead of as a filter afterwards.

`part2.Circuit` grows the wire outwards from **loose ends**: an end is a trace
cell whose wire leaves it for a cell that is still damaged, recorded as
`(cell, side)` and ranked by the order it appeared. A partial repair is then
always a set of disjoint wire fragments:

* `extend(end, shape)` moves the wire at an end into the damaged cell at its
  tip: that cell takes `shape`, the wire leaves through the cell's other side,
  and either a new end appears there, or the wire runs into an intact trace,
  which merges two fragments (and closes the end that trace was reaching out
  with). Undoable: a `Step` records what to put back.
* fragments are tracked with a union-find that can be rewound (`link`/`cut_to`),
  so `extend` refuses any move that would close a loop while damaged traces are
  still unplaced — a circuit is only ever completed by the very last trace.
* `search` picks the end whose tip has the fewest shapes left (and among those,
  the newest end, which keeps the search running along one corridor instead of
  spraying), and `branch` tries the shapes there. When nothing is left to place,
  `one_loop` walks the circuit and confirms it passes every trace exactly once.

Every step also re-checks the shapes still possible for the damaged neighbours
of the cell it just settled, which is where dead ends show up early.

The search finds the repair after 52 888 states, in 8.24 s and 21 MB, and its
total print time is **8 720 442 845**.

## Validation

All worked examples in the two problem texts reproduce their published numbers
(`test_day9.py` prints the deduced/repaired boards too):

| sample | part 1 expected → got | part 2 expected → got |
| --- | --- | --- |
| 3×3 tiny | 50 104 → 50 104 | — |
| corner | 290 521 → 290 521 | 662 985 → 662 985 |
| scratch | 1 853 455 → 1 853 455 | 2 663 193 → 2 663 193 |

The repaired 10×10 scratch board is rebuilt tile for tile identical to the one
printed in the problem text, and the final answer is confirmed by
`one_loop`, which checks that the wire passes every one of the 19 606 − 580 =
19 020 traces exactly once and returns to where it started.
