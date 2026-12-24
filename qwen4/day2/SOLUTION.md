# Day 2 — Fulminating Farmland: Solution

## Problem summary

Waypoints repeat in the six-colour pattern `roygbv` (red, orange, yellow,
green, blue, violet). The robot starts at a red waypoint. An instruction is a
colour; the robot travels to the *next* waypoint of that colour, i.e. a step
of `(target - current) mod 6`, where a remainder of 0 counts as a full loop
of 6 (same colour → distance 6, not 0).

- **Part 1:** sum the distances of the program in `input.txt`.
- **Part 2:** rearrange the multiset of colours in the program so that the
  robot always takes the *furthest* remaining instruction, and sum the
  distances of that rearrangement.

## Approach

### Part 1 (`solve1.py`) — single pass, O(n)

Map each colour to its index in `"roygbv"`. Keep the current waypoint index
and, for each instruction, add `(target - position) % 6 or 6` to the total
and advance. One pass over the 1066-character program; no data structures
beyond a six-entry lookup dict.

```python
distance += (target - position) % PERIOD or PERIOD
```

### Part 2 (`solve2.py`) — greedy furthest move, O(6n)

The Elves' trick: whenever the robot moves, spend the remaining instruction
that moves it the furthest. From the waypoint at index `p`, the colour
`(p - k) mod 6` sits at distance `6 - k` (k = 0 is the same colour: a full
loop of 6). Distances from any position to the six colours are all
distinct, so the greedy choice is unique: walk `k = 0, 1, …, 5` and take the
first colour that still has instructions left.

Implementation keeps a `collections.Counter` of remaining instructions and
picks greedily once per instruction — no sorting, no search:

```python
for k in range(PERIOD):            # k = 0 is distance 6, k = 5 is distance 1
    target = (position - k) % PERIOD
    if left[COLORS[target]]:
        left[COLORS[target]] -= 1
        distance += PERIOD - k
        position = target
        break
```

This is exactly the trick described in the problem. `run_tests.py` also
verifies it equals the exhaustive optimum: for 300 random programs of length
≤ 8, the greedy total matched the maximum over *all* distinct rearrangements
(brute force via `itertools.permutations`), so the heuristic is in fact
optimal at that scale.

## Validation

Sample inputs from the problem texts live in `samples/` and are checked
end-to-end (solver run as a subprocess, stdout compared) by `run_tests.py`:

| Part | Program               | Expected | Got |
|------|-----------------------|----------|-----|
| 1    | `obbvb`               | 16       | 16  |
| 1    | `roygbv`              | 11       | 11  |
| 1    | `vbgyor`              | 30       | 30  |
| 1    | `vvvvvv`              | 35       | 35  |
| 2    | `rybryb`              | 32       | 32  |
| 2    | `vrvbvg`              | 33       | 33  |
| 2    | `groovyyoyo`          | 55       | 55  |
| 2    | `roygbvroygbvroygbv`  | 103      | 103 |

Both final answers were additionally cross-checked against an independent
implementation (part 1 by searching the next occurrence in an explicit
12 000-character waypoint string; part 2 by a max-over-all-colours
selection loop): identical results.

Lint/diagnostics: `ruff check` clean, `ruff format` clean, and the language
server reports **0 diagnostics** (no errors, no warnings, any severity) for
`solve1.py`, `solve2.py`, `run_tests.py`. All shell commands were bounded
with `timeout 300` (5 minutes); nothing came close.

## Results

- **Part 1 answer: `3880`** (written to `output1.txt`)
- **Part 2 answer: `6391`** (written to `output2.txt`)

## Performance (measured on this machine)

Input: 1066 instructions (`y`×299, `r`×243, `v`×214, `b`×160, `o`×150).

| Solver  | Wall clock (per run, incl. interpreter start) | Peak RSS |
|---------|-----------------------------------------------|----------|
| part 1  | ~8–10 ms                                      | ~10.5 MB (10 432–10 564 KiB) |
| part 2  | ~8–9 ms                                       | ~10.4 MB (10 432–10 532 KiB) |

Measured with `/usr/bin/time -v` (Maximum resident set size) and
`date +%s%N` around the process; best of 5 runs. Essentially all of the
wall time and memory is CPython interpreter startup — the algorithms
themselves are a single linear pass over 1066 characters (part 2 does at
most 6 counter checks per instruction).

## Files

- `solve1.py` — part 1 solver (`python3 solve1.py [file]`, default `input.txt`, `-` = stdin)
- `solve2.py` — part 2 solver (same CLI)
- `samples/` — the 8 sample programs from the problem texts
- `run_tests.py` — sample checks + greedy-vs-brute-force optimality check
- `output1.txt`, `output2.txt` — final answers