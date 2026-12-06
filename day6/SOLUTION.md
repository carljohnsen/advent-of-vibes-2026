# Day 6: Obscured Airfield — solution

**Answers:** part 1 `1249` (in `output1.txt`), part 2 `30,52` (in `output2.txt`).

Python 3.12, standard library only, no third-party imports.

## The shape of the problem

The manual is a graph: one line per light, `id-neighbour,neighbour`, connections undirected.
The real input has **1681 lights and 3280 wires**, and exactly four lights have two wires
(`509, 903, 1267, 1282`) — so the grid is **41 × 41** and those four are its corners.

Both parts are answered from a single reconstruction of the grid, and the reconstruction needs
no backtracking and no guessing about which way is up.

## Part 1 — unfold with three breadth-first searches

Name a corner `A`, the corner opposite it `C` (the far one, so `A`'s two neighbours-in-the-square
`B` and `D` are the remaining pair). In a grid, graph distance *is* Manhattan distance, so for any
light `v` at row `r`, column `c` with `span = n - 1`:

```text
d(A, v) = r + c            d(B, v) = r + span - c        d(D, v) = span - r + c
r = (d(A, v) + d(B, v) - span) / 2         c = (d(A, v) + d(D, v) - span) / 2
```

Three BFS runs from `A`, `B`, `D` therefore place every light; `span = d(A, C) // 2 = 40`.
The answer is the light at `(span // 2, span // 2) = (20, 20)` → **1249**.

*Why the embedding is exactly the grid, not merely a drawing of it* (`day06.check`): the placement
fills the `41 × 41` cells bijectively, every wire maps to a unit step (so the manual is a subgraph
of the lattice), and the wire count equals the lattice's `2·41·40 = 3280`. Subgraph + equal edge
count ⇒ same graph. The check runs on every `embed` call, so a wrong reconstruction would raise,
not print a wrong answer.

## Part 2 — orient it

The unfolding above is right up to a flip/rotation, which is a *scaled isometry* of the plane.
Two lights pin an isometry down to exactly two candidates (rotation or reflection), and light 3
picks the right one — no search over eight symmetries.

Doing the algebra as complex numbers (`day06.mul`, `divide`, `conj`) makes both candidates one line
each: `twist = (real₂ − real₁) / (frame₂ − frame₁)` for the rotation, and the same with the
denominator conjugated for the reflection. Everything is `fractions.Fraction`, so the answer is
exact — no float ever touches it, and the code refuses a non-integral result before printing one.

Light `2026` sits at frame `(10, 14)` → **`30,52`**.

*Cross-checked independently* by solving the affine map with plain 3×3 Gaussian elimination instead
of complex numbers: `x = r + 20`, `y = 66 − c`. The real airfield turns out to use unit wire length
(`|Δreal|² / |Δframe|² = 1` for all three anchor pairs) and the "rotation" is a pure flip
(`x`'s column and `y`'s column are orthonormal, determinant −1). Under that map the middle light
1249 would sit at `40,46`.

## Files

| file | what it is |
| --- | --- |
| `day06.py` | the solution; `python3 day06.py [part1\|part2\|both] [input-file]` |
| `test_day06.py` | the puzzle's worked example as a 10-test suite (`python3 -m unittest test_day06`) |
| `sample_input.txt` | the 9-light manual from the puzzle text |
| `sample_output1.txt` | expected `6` |
| `sample_output2.txt` | expected `12,22` (sample anchors `11,20 / 10,22 / 12,20`, light 7) |
| `bench.py` | wall clock + memory on the real input (`python3 bench.py [repeats]`) |
| `input.txt`, `output1.txt`, `output2.txt` | puzzle input and final answers |

`test_day06.py` covers: wires read in both directions; the embedding being the puzzle's drawing up
to symmetry (all 81 pairwise wire-distances match); the middle light being 6; the worked example's
`12,22`; every anchor being reproduced by the chosen orientation; the reflection branch firing when
the anchors are mirrored; and the real input embedding as a genuine square.

## Performance

Real input — 1681 lights, 3280 wires, a 41 × 41 grid — on Python 3.12.3, warm process,
500 repeats (`python3 bench.py 500`). `tracemalloc` is off while the clock runs, so these are
unencumbered times:

| stage | median | min | max | heap high-water |
| --- | --- | --- | --- | --- |
| `parse_manual` | 1.32 ms | 1.26 ms | 2.75 ms | 633 KiB |
| the three BFS walks alone | 1.01 ms | 0.97 ms | 1.77 ms | 110 KiB |
| `embed` (parse + BFS + the `check` proof) | 3.51 ms | 3.39 ms | 4.81 ms | 928 KiB |
| **part 1 end to end** | **3.71 ms** | 3.55 ms | 4.88 ms | 928 KiB |
| part 2's orientation, given the grid | 0.032 ms | 0.031 ms | 0.131 ms | 2.6 KiB |
| **part 2 end to end** | **3.61 ms** | 3.46 ms | 5.10 ms | 928 KiB |

So almost everything is parsing and breadth-first search; the exact rational geometry is
32 µs and 2.6 KiB. Both parts cost the same because they share the one unfold —
`day06.py both` takes 22–24 ms of wall clock in total, not twice as much.

End to end from a cold interpreter (peak RSS read from `/proc/self/status` in the child, so
nothing but the solution is counted):

| | wall clock | peak RSS |
| --- | --- | --- |
| empty `python3 -c` | 9–10 ms | 9.6–9.8 MiB |
| `day06.py both input.txt` | 22–24 ms | 13.0 MiB |

The solution therefore adds about **3.2–3.4 MiB** of memory and ~13 ms, of which only ~4 ms is
the puzzle work itself — the rest is interpreter start-up and importing `day06`.

Cost is `O(n²)` in the side length: three BFS searches over `n²` lights, plus the `O(n²)`
`check` that proves the reconstruction is the grid. The heap is dominated by the adjacency map
and the three distance dictionaries (~900 KiB for 1681 lights).
