# Day 5 — Rhythmic Factory

## Files

| File | Purpose |
| --- | --- |
| `microwave.py` | Shared model: parses button labels into callables `value -> new value`; `spread()` closes a value set under ≤ *n* presses |
| `part1.py` | Part 1 solution (prints the sum) |
| `part2.py` | Part 2 solution (prints the sum) |
| `sample.txt` | Example buttons from the problem text: `[9] [*9] [/2] [1->9] [oct] [bksp]` |
| `expected1.txt` / `expected2.txt` | Expected sums from the problem text: `4268` / `35332647` |
| `test_samples.py` | Validates both parts against the worked example |
| `measure_performance.py` | Runs both parts on `input.txt`, reports wall time and peak memory |
| `output1.txt` / `output2.txt` | Final answers for `input.txt` |

## Model

A screen value is an integer; the display is `str(value)` (no leading zeros).
Each button parses (via regexes in `microwave.parse`) into one lambda:

- `[A]` — `a if v == 0 else v * 10 + a` (appending to a displayed `0` replaces it;
  arithmetically `0 * 10 + a`, but written to mirror the spec)
- `[*A]` — `v * a`
- `[/A]` — `v // a`
- `[A->B]` — `int(str(v).replace(a, b))` (matches the spec's `[0->8]` on `0` → `8`)
- `[oct]` — the digits of the octal representation as a number
- `[bksp]` — `v // 10` (a single digit falls to `0`, and `0` stays `0`)

Every string→number conversion funnels through one helper, `_digits`, whose
contract is "argument is a digit-only string" (regex-validated label groups,
`str.replace` between digits, or the digit-only tail of `oct()`), so `int()`
cannot raise there. That single call carries the rule's own documented
`# pi-lens-ignore: unchecked-numeric-parse-python` valve for this
undecidable-false-positive shape.

## Part 1 — at most three presses, no screen limit

`microwave.spread` iterates three rounds of
`seen |= {button(v) for v in seen for button in buttons}`, so after round *k*
the set holds everything reachable in ≤ *k* presses; the answer is the sum of
the distinct values. With depth 3 there are at most 9³ = 729 press sequences,
so the search is trivially small.

## Part 2 — any number of presses, four-digit screen

A press whose result would exceed four digits does nothing. Every button
preserves the digit count except `[A]`, `[*A]` and `[oct]`, and for those the
result exceeds four digits exactly when it is > 9999 — so one guard,
`result < 10_000`, captures the safety feature for all six button kinds.
Every reachable state therefore lies in `0..9999`, and a plain DFS over that
finite state space (visited set + stack) terminates quickly. No-effect presses
need no special handling: they leave the state unchanged, which is already
visited.

## Validation

- `python3 test_samples.py` → both parts reproduce the worked example exactly
  (4268 and 35332647).
- Both answers were cross-checked with independent brute-force implementations:
  exhaustive enumeration of all 820 press sequences for part 1 (88 distinct
  values, max 777) and a fixed-point iteration over the 10 000 states for
  part 2 (9114 distinct values reachable, max 9999). Both agree.
- `ruff check` passes and `ruff format` is applied to all five Python files.
- Language server reports 0 errors and 0 warnings across all five files
  (the one suppressed finding is the documented `_digits` valve above).

## Results

| Part | Answer |
| --- | --- |
| 1 | `14771` (`output1.txt`) |
| 2 | `43203833` (`output2.txt`) |

## Performance (`input.txt`, Python 3.12)

Measured with `measure_performance.py` (in-process) and `/usr/bin/time`
(end-to-end subprocess):

| Part | Solve wall time | Peak RSS (solve) | End-to-end wall | Max RSS (process) |
| --- | --- | --- | --- | --- |
| 1 | 0.043 ms | 11.3 MiB | 0.01 s | 11.7 MiB |
| 2 | 7.97 ms | 12.2 MiB | 0.02 s | 12.3 MiB |

Neither problem approaches any size or complexity cliff: part 1 explores at
most a few hundred sequences, and part 2's four-digit screen bounds the state
space at 10 000 values.
