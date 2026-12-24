# Lava Flows — Advent of Vibes 2026, Day 7

Solutions for both parts of *Day 7: Lava Flows* in pure standard-library Python 3.

## Results

| Part | Question | Answer | File |
|------|----------|--------|------|
| 1 | Coordinates of the `SHOVEL` | `17845,13930` | `output1.txt` |
| 2 | Coordinates of the giant `X` | `11957,19491` | `output2.txt` |

## The problem, and why it is harder than it looks

Instructions come in three forms — `N is at x,y` (absolute), `N is dx,dy from M`
(offset), and `N is between P and Q` (exact midpoint) — and the puzzle warns that
most instructions are "extra unrelated" distractors.

The real `input.txt` (825 instructions) has three surprises:

1. **~340 referenced locations are never defined** ("holes" such as `H`, `NTCWSQ`,
   …). They form distractor clusters (e.g. `G is +0,-0 from H`) that no
   dependency-tracing approach can resolve — and must ignore.
2. **193 locations have multiple instructions.** They are not contradictions:
   every instruction is a true statement about one underlying configuration, so
   the whole input is a *system of linear equations* that happens to be
   redundantly described.
3. **`X` is never the subject of any instruction.** It appears exactly once, in
   `JQ is between X and TKVK`, while `JQ` has a twin instruction
   `JQ is between GBJ and TKVK`. Subtracting the two forces `X = GBJ`, but
   neither `JQ`, `GBJ`, nor `TKVK` is reachable by forward tracing — part 2
   genuinely requires solving the constraint system, not tracing a dependency
   chain. The system is also underdetermined overall (114 free variables after
   reduction); the puzzle is well posed only because `SHOVEL` and `X` happen to
   be uniquely determined *within* it.

## Approach (`lava.py`)

Every instruction is rewritten uniformly as a linear equation over coordinates:

```
N is at x,y        ->    N             = (x, y)
N is dx,dy from M  ->    N - M         = (dx, dy)
N is between P,Q   ->    2*N - P - Q   = (0, 0)
```

The solver then runs five stages, each of which either produces the answer or
raises loudly:

1. **Propagation** — repeatedly solve any equation with exactly *one* unknown
   for it. This single uniform rule handles `from`/`between` in every direction
   (forward and backward). All assigned values are *forced*: they hold in every
   solution of the system. This alone resolves all of `SHOVEL`'s chain
   (293 of 939 variables get forced values, including every `is at` anchor).
2. **Exact linear algebra** — the remaining equations are restricted to the
   unknown columns (known values move to the right-hand side) and solved with
   sparse Gauss-Jordan elimination over `fractions.Fraction` (unit-coefficient
   pivot preference keeps numbers small). 646 unknowns, 532 equations, rank
   532, no `0 = nonzero` row → the system is **consistent**.
3. **Verification** — the resulting full assignment (free variables set to 0)
   is substituted back into *all 825 instructions*: 0 violations. Any
   inconsistent input would be reported here instead of answered.
4. **Uniqueness proof** — a location's answer is only returned if it is the
   same in *every* solution. Locations resolved in stage 1 are forced by
   definition; for the rest (like `X`) a null-space test is run: the RREF null
   space is spanned by one vector per free variable (114 of them), and `X`'s
   coordinate must be 0 in every basis vector — it is, so `X` is unique.
5. **Output** — coordinates are printed as `x,y` (exact; fractions would only
   appear if a midpoint were non-integral).

`part1.py` calls `locate(text, "SHOVEL")`, `part2.py` calls `locate(text, "X")`.

### Independent cross-checks performed during development

- Re-solving with 5 **random** free-variable assignments (instead of 0) leaves
  `X = (11957, 19491)` and `SHOVEL = (17845, 13930)` invariant, and every such
  assignment satisfies all 825 instructions.
- The solver pipeline was stress-tested on 1000 randomly generated consistent
  instances (anchors, offsets, midpoints, self-referential and duplicate
  instructions): every one is solved and verified with 0 violations.
- Sanity: the solved configuration gives `X = GBJ = (11957, 19491)` and
  `JQ = (5978.5, 9745.5)`, matching the identity `X = GBJ` forced by the two
  `JQ` instructions.

## Validation against the problem's samples

- `samples/sample1.txt` — the example from the problem text.
  `python3 part1.py samples/sample1.txt` → `10185,13797` = `samples/expected1.txt` ✔
- `samples/sample2.txt` — the part 2 text has no sample, so one was constructed
  from the part 1 example using the same twin-`JQ` trick the real input uses:
  `JQ is between X and TKVK`, `JQ is between GBJ and TKVK`, `GBJ is at 100,200`
  (plus the example lines). `python3 part2.py samples/sample2.txt` → `100,200`
  = `samples/expected2.txt` ✔ (and `part1.py` on it still returns `10185,13797`).

## Performance (measured with GNU `/usr/bin/time -v`, `timeout 300` wrapper)

| Run | Wall clock | Peak RSS |
|-----|-----------|----------|
| `part1.py input.txt` | 0:00.05 | 14 704 KB (~14.4 MB) |
| `part2.py input.txt` | 0:00.05 | 14 716 KB (~14.4 MB) |

The wall clock is dominated by interpreter startup; the solve itself is ≈0.04 s
(propagation is instant, the 646×532 exact RREF takes ≈0.03 s). Memory is
negligible — the whole input is 23 KB.

## Files

```
lava.py                  solver library (parse, propagate, RREF, verify, locate)
part1.py                 CLI: prints the SHOVEL's coordinates      -> output1.txt
part2.py                 CLI: prints X's coordinates               -> output2.txt
samples/sample1.txt      part 1 sample (from the problem text)
samples/expected1.txt    10185,13797
samples/sample2.txt      part 2 sample (constructed, twin-JQ trick)
samples/expected2.txt    100,200
output1.txt              17845,13930   (final part 1 answer)
output2.txt              11957,19491   (final part 2 answer)
```

Usage: `python3 part1.py [input-file]` / `python3 part2.py [input-file]`
(default `input.txt`). Code is typed, lint-clean (`ruff check` passes) and the
language server reports 0 errors / 0 warnings.