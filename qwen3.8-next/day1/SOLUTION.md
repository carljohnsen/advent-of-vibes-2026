# Day 1: Dusty Shed — solution write-up

Advent of Vibes 26, day 1. Puzzle statements: `part1.txt`, `part2.txt`. Input: `input.txt`
(1995 container IDs, 500 distinct, 7980 bytes).

## Problem

| Part | Ask | Answer |
| --- | --- | --- |
| 1 | product of the **three most common** IDs | **182499840** |
| 2 | product of the **three least common** IDs | **138043584** |

Both parts are the same computation over a frequency table, read from opposite ends. The worked
example in the texts gives 76 × 57 × 43 = 186276 (most common) and 45 × 78 × 55 = 193050
(least common), which is what `tests.py` checks.

## Approach

Pure standard library, one frequency table plus a sort:

1. `parse_ids(text)` — split on whitespace, `int()` each token; a non-numeric token aborts with a
   clear message instead of a bare traceback.
2. `Counter(ids)` — frequency of every ID.
3. `most_common` / `least_common` — sort the *distinct* IDs by `(-count, id)` or `(count, id)` and
   take the first three. Sorting the 500 distinct IDs (not the 1995 lines) keeps the order total
   and the tie-break explicit.
4. `math.prod(...)` — multiply the three IDs.

Ties are broken by ascending ID so the result is reproducible. For the real input the tie-break
never actually fires: the frequency histogram is

```
frequency : number of IDs
    7     :   1     ← 890
    6     :   2     ← 267, 768
    5     : 170
    4     : 150
    3     : 174
    2     :   1     ← 938
    1     :   2     ← 224, 657
```

the top-3 cut falls between frequency 6 and 5, and the bottom-3 cut between 2 and 3 — so both
answers are unambiguous regardless of tie policy.

- Part 1: 890 × 267 × 768 = 182499840
- Part 2: 224 × 657 × 938 = 138043584

Complexity: **O(n + d log d)** time, **O(d)** extra memory, with n = 1995 IDs and d = 500 distinct
IDs — i.e. linear in the input up to a 500-element sort.

## Files

| File | Role |
| --- | --- |
| `part1.py` | solution for part 1; `python3 part1.py [input]` (falls back to stdin) |
| `part2.py` | solution for part 2; same CLI |
| `sample.txt` | the 21-ID example from the puzzle texts |
| `sample1.expected.txt`, `sample2.expected.txt` | expected outputs 186276 / 193050 |
| `tests.py` | runs both solutions over `sample.txt` and diffs stdout against the expectations |
| `bench.py` | wall-clock + memory benchmark over `input.txt` |
| `output1.txt`, `output2.txt` | final answers for the real input |

```console
$ python3 tests.py
PASS  part1: expected 186276, got '186276'
PASS  part2: expected 193050, got '193050'
$ python3 part1.py input.txt > output1.txt   # 182499840
$ python3 part2.py input.txt > output2.txt   # 138043584
```

Cross-check (independent of the Python code): `sort -n input.txt | uniq -c` piped through
`sort -k1,1nr -k2,2n | head -3` / `sort -k1,1n -k2,2n | head -3` and multiplied in `awk` yields the
same 182499840 and 138043584.

## Performance

Measured with `bench.py` (50 CLI launches, 200 in-process `solve()` calls) on WSL2
(Linux 5.15.167.4-microsoft-standard-WSL2, x86_64), **AMD Ryzen 7 9800X3D 8-Core Processor**
(16 logical CPUs), 48 GB RAM, CPython 3.12.3.

| Part | End-to-end CLI wall clock (median / min / max, n=50) | Peak RSS, max over 50 launches | `solve()` only (median of 200) | `solve()` peak Python allocation |
| --- | --- | --- | --- | --- |
| 1 | 8.16 ms / 7.66 ms / 9.03 ms | 13216 KiB (12.9 MiB) | 0.184 ms | 163.0 KiB |
| 2 | 7.98 ms / 7.60 ms / 10.11 ms | 13744 KiB (13.4 MiB) | 0.182 ms | 163.0 KiB |

Notes:

- The algorithm itself is ~0.18 ms; ≈98 % of the CLI wall clock is CPython interpreter start-up,
  which dominates any 8 ms single-digit-millisecond run.
- `bench.py` reports peak RSS via `getrusage(RUSAGE_CHILDREN)`, i.e. the *worst* of the 50 launches.
  A single run measured with `/usr/bin/time -v` peaked at **11036 KiB (10.8 MiB)** for part 1 and
  **11012 KiB (10.8 MiB)** for part 2 — effectively the ~10 MiB floor of an empty CPython 3.12
  interpreter; the puzzle data itself accounts for only ~163 KiB of traced allocations.
- Static checks: primary Python LSP confirmed clean on `part1.py`, `part2.py`, `tests.py`,
  `bench.py` (0 errors, 0 warnings), and the `ast-grep` runner reports 0 findings. The `opengrep`
  auxiliary scanner was session-demoted during this session and never answered, so that one scanner
  could not confirm — it reported nothing rather than reporting a finding.
