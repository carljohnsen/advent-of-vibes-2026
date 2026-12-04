# Day 4: Perilous Pier — solution

**Answers: part 1 = `7920`, part 2 = `1912`** (`output1.txt`, `output2.txt`)

## The problem

A barcode is a string over `r o y g b v` with `?` for illegible cells. `k` printer
instructions are replayed cyclically and truncated to the barcode length, so they
print a barcode of period `k`, and they succeed iff every legible cell agrees with
the instruction at position `i mod k`. Part 1 asks for the sum of the minimum `k`
over 4001 short barcodes; part 2 asks for the minimum `k` of the single 20000-cell
barcode left after deleting all newlines.

## Key insight

> Two legible cells a distance `d` apart that **disagree** rule out every `k` that
> divides `d`. Call such a `d` *bad*. A length `k` works iff none of
> `k, 2k, 3k, … < n` is bad — and `k = n` always works.

So the task is not "search over programs" (6^k of them) but "find the smallest `k`
whose multiples are all conflict-free". Two consequences that make this cheap:

1. `d = k` is always probed, so **a working `k` must itself be conflict-free** —
   the answer is the smallest conflict-free distance whose multiples are clean too.
2. A whole distance `d` is decided by **one shift** of a bit-packed barcode: with
   bit `i` of `MASK[c]` marking a legible `c` at position `i`,

   ```python
   pair  = legible & (legible >> d)          # positions both legible, d apart
   agree = OR over c of (MASK[c] & (MASK[c] >> d))   # … that read the same colour
   bad   = bool(pair & ~agree)
   ```

   Python's arbitrary-precision `int` is the bitset, so a 20000-cell barcode is
   7 masks of 2.5 KiB and each probe costs a handful of bigint ops. No numpy, no
   bitarray, no external dependency.

`instruction_length` then reads almost like the prose:

```python
legible, masks = _bitmasks(barcode)
return next(k for k in range(1, length + 1)
            if not any(_is_bad(legible, masks, d) for d in range(k, length, k)))
```

`_is_bad` is `@cache`d, so a distance probed while rejecting `k = 1` is reused for
every other `k` that shares it (part 1: 3419 probes answered 15125 lookups).

## Files

| file | role |
| --- | --- |
| `pier.py` | core: `_bitmasks`, `_is_bad`, `instruction_length` (pure, reusable) |
| `part1.py` | `input.txt` → sum over barcodes → `output1.txt` |
| `part2.py` | `input.txt` → newline-stripped barcode → `output2.txt` |
| `check.py` | sample/prose validation + an independent brute-force solver |
| `samples/part{1,2}_{input,expected}.txt` | samples from the problem texts, expected `16` / `16` |

Run: `python3 part1.py [input] [output]`, `python3 part2.py [input] [output]`,
`python3 check.py`.

## Validation

`python3 check.py` → **23/23 PASS**, exit 0. It checks

- every worked example in the prose (`3 2 5 4 1 1`) and that each quoted program
  (`rgb`, `vr`, `ovyvo`, `bvbg`, `b`, `r`) really reproduces that barcode;
- that the part 2 document collapses to exactly the long barcode the prose quotes,
  and that its quoted program `rrovbrgogryybvro` (16 instructions) reproduces it;
- the sample totals **16** and **16**;
- agreement with `brute_force`, a second implementation that walks residue classes
  directly and shares no code with `pier.py`.

Independence was pressed further than the samples:

- 4000 random barcodes (lengths 1–14) — `pier` vs `brute_force`: 0 mismatches.
- Real input, part 1: `brute_force` total **7920** = `output1.txt`.
- Real input, part 2: `brute_force` on the 20000-cell barcode → **1912** = `output2.txt`.
- A witness of length 1912 (first legible colour of each residue class) was
  confirmed to reproduce the whole giant barcode.
- Minimality is by construction: of the 19999 distances below 20000 only **28** are
  conflict-free, and the smallest is `1912` — so no `k < 1912` can pass its own
  `d = k` probe. The 10 multiples of 1912 below 20000 are all conflict-free; the
  other 18 clean distances sit at 19964…19998. (The input is planted with a period
  of 1912; ~33% of cells are legible.)

## Running time and memory

Python 3.12.3, x86_64 Linux. `wall clock` is end-to-end (`/usr/bin/time`, best of 5,
including interpreter start-up); `solve` is the algorithm alone, `time.perf_counter`,
5 runs with the memo cache cleared.

| part | input | wall clock | solve | max RSS | RSS above interpreter |
| --- | --- | --- | --- | --- | --- |
| 1 | 4001 barcodes ≤ 8 cells | 0.02 s | 9.2 ms | 12.6 MB | ≈ 2.4 MB |
| 2 | 1 barcode, 20 000 cells | 0.02 s | 17.3 ms | 12.2 MB | ≈ 2.0 MB |

Bare `python3 -c pass` peak RSS is 10.2 MB, so the solver itself costs ~2 MB —
mostly the memo cache and, in part 1, per-barcode bigint masks; the 7 bitsets of the
giant barcode are only 7 × 2.5 KiB ≈ 18 KiB. Part 2 issues 1921 distance probes
(~1 per rejected `k`, since a bad `d = k` rejects immediately).

Tooling: the language server reports 0 diagnostics for all four modules, and
`ruff check .` passes. (Under a maximal `--select ALL` ruleset the only hits are
style opinions — a copyright header, `print` in a CLI script, `len(argv) > 2` as a
magic value — no correctness, typing, or unused-import findings.)

Complexity: a probe costs `O(c·n/w)` machine-word ops (`c ≤ 6` colours, `w = 64`);
probes are ≤ `n` per barcode thanks to early bail, so worst case `O(n²/w)` word
ops — ≈ 6 M word ops for `n = 20000`, which is what the 17 ms above measures. Space
is `O(c·n/w)` bytes plus the memo cache.
