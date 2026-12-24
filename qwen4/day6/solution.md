# Day 6 — Obscured Airfield

Solution for the two-part "Obscured Airfield" puzzle, in standard Python 3
(no third-party dependencies). All logic lives in a small shared module; each
part is a thin script around it.

## Files

| File                  | Role                                                        |
| --------------------- | ----------------------------------------------------------- |
| `airfield.py`         | Shared core: parsing + grid geometry + both part solvers.    |
| `part1.py`            | Part 1 entry point. Reads `input.txt`, writes `output1.txt`. |
| `part2.py`            | Part 2 entry point. Reads `input.txt`, writes `output2.txt`. |
| `validate.py`         | Runs both parts against the samples from the problem texts.  |
| `sample_input.txt`    | The 3×3 example grid from the problem statement.             |
| `sample1_expected.txt`| Expected Part 1 sample answer (`6`).                         |
| `output1.txt`         | Final Part 1 answer.                                          |
| `output2.txt`         | Final Part 2 answer.                                          |

## Approach

### 1. Reconstruct the grid from the wiring (`airfield.py`)

The manual lists, for each light, the lights it is wired to. Wires are
symmetric and each wire appears on only one side, so the first step is to close
the adjacency relation (`parse_manual`).

The grid is a full square, so the number of lights `n` is a perfect square and
`side = isqrt(n)` (here `n = 1681 = 41²`, so `side = 41`).

To recover each light's `(row, col)` position from the wiring alone:

1. **Corners are the only lights with exactly two wires.** In a square grid the
   four corners have degree 2, edge lights degree 3, interior lights degree 4.
2. Pick a corner `A`, then an **adjacent** corner `B` (BFS distance `side-1`
   from `A`; the opposite corner would be at distance `2·(side-1)`).
3. Because the grid is unobstructed, BFS distance equals Manhattan distance.
   With `A = (0,0)` and `B = (0, side-1)`, for any light `L = (r, c)`:

   ```
   dist_A(L) = r + c
   dist_B(L) = r + (side - 1 - c)
   ```

   Solving the two linear equations gives `r` and `c` by plain integer
   arithmetic — no search, no backtracking.

The recovered coordinates are unique only up to the eight symmetries of the
square (rotations/reflections), which is exactly the information the wiring
carries. That ambiguity is harmless: Part 1's target is symmetry-invariant, and
Part 2 resolves it explicitly.

### 2. Part 1 — the middle light

The centre of an odd×odd grid is the single cell
`((side-1)//2, (side-1)//2)` = `(20, 20)`. It is fixed by every symmetry of the
square, so it is well defined regardless of which orientation the reconstruction
happens to pick. Look up the light at that coordinate.

**Answer: `1249`.**

### 3. Part 2 — orient, then locate light 2026

Lights 1, 2 and 3 are pinned to world coordinates `(47,30)`, `(29,59)`,
`(56,35)`. For each of the eight symmetries of the square we apply it to the
reconstructed coordinates and compute the translation that maps light 1 onto its
anchor. The (unique) symmetry that *also* maps lights 2 and 3 onto their anchors
fixes the true orientation; light 2026's world position then follows from the
same transform.

**Answer: `30,52`.**

## Validation

- **Samples** (`validate.py`): Part 1 centre on the 3×3 example → `6`; Part 2
  with the example anchors (lights 1,2,3 at `(11,20)`,`(10,22)`,`(12,20)`) puts
  light 7 at `(12,22)` — both match the problem statement.
- **Invariants on the real input**: the reconstructed coordinates form a
  contiguous `41×41` block; every wire joins two lights that are orthogonal
  neighbours; and every light's degree matches what its position implies
  (corner=2, edge=3, interior=4).
- **Uniqueness**: exactly one of the eight orientations aligns all three anchor
  lights, so the Part 2 answer is unambiguous.
- **Cross-check**: Part 2's result is reproduced independently by applying the
  orientation to the displacement `coords[2026] - coords[1]` added to light 1's
  world position.

The language server reports **0 diagnostics (no errors, no warnings)** across
`airfield.py`, `part1.py`, `part2.py` and `validate.py`.

## Performance

Measured on the real input (`input.txt`, 1560 lines / 1681 lights), Python
3.12.3:

| Run            | Wall clock (median of 7) | Peak resident set size |
| -------------- | ------------------------ | ---------------------- |
| `part1.py`     | ~12.0 ms                 | ~11.8 MiB              |
| `part2.py`     | ~11.7 ms                 | ~11.8 MiB              |

The wall clock is dominated by Python interpreter start-up; the actual
algorithmic work is sub-millisecond:

| Computation (in-process)      | Time    |
| ----------------------------- | ------- |
| Part 1 (centre lookup)        | ~1.5 ms |
| Part 2 (orient + locate)      | ~1.0 ms |

Peak memory is essentially the interpreter baseline; the puzzle's data
structures (adjacency, coordinates for 1681 lights) occupy well under 1 MiB.
Both parts run comfortably within the 5-minute bound (they finish in ~12 ms).
