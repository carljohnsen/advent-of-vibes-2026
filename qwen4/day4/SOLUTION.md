# Day 4: Perilous Pier — Solution

## The key insight (shared by both parts)

The printer repeats an instruction pattern of length `k` and cuts it off at
the barcode's length. So a pattern of length `k` reproduces a barcode of
length `n` **exactly when** every pair of legible cells (not `?`) that share
a residue class modulo `k` shows the same colour. If that holds, each residue
class is assigned its shared colour and every `?` cell freely matches
whatever lands on it; if a class contains two different known colours, no
single pattern slot can hold both.

Equivalently: call a distance `d` between two legible cells of *different*
colours a **bad distance**. A pattern of length `k` works iff `k` divides no
bad distance (cells `d` apart land in the same slot iff `k | d`). The answer
is the smallest such `k`, and `k = n` always works, so the minimum is at
most `n`.

## Part 1 — `part1.py`

Lines are short (2–8 characters), so for each barcode we simply try
`k = 1, 2, …` and bucket the legible colours by `i % k` with a dict; the
first `k` whose buckets never clash is the answer (a `for … else` loop does
this in one expression). The total is the sum over all 4001 lines.

**Answer: `7920`** (written to `output1.txt`).

## Part 2 — `part2.py`

The document is one 20 000-cell barcode, so the per-`k` residue scan is too
slow. Instead we collect *all* bad distances at once with per-colour
bitmasks (Python big integers):

- `mask_c` — bit `i` set iff cell `i` shows colour `c`; `known` = OR of all.
- For each distance `d`: `known & (known >> d)` marks cell pairs where both
  cells are legible; `OR_c (mask_c & (mask_c >> d))` marks those pairs where
  both cells show the same colour. Any difference means a conflicting pair
  `d` apart, so `bad[d] = 1`.
- The answer is the smallest `k ≥ 1` for which no multiple of `k` is bad.

This is pure built-in Python (ints, `bytearray`, generators) with no
dependencies.

**Answer: `1912`** (written to `output2.txt`).

## Files

| File | Purpose |
| --- | --- |
| `part1.py` / `part2.py` | Solutions (`python3 partN.py [input] [output]`) |
| `sample1.txt` / `sample2.txt` | Samples from the problem texts |
| `input.txt` | Final input |
| `output1.txt` / `output2.txt` | Final answers: `7920` and `1912` |

## Validation

- **Part 1 sample**: total `16` (3 + 2 + 5 + 4 + 1 + 1); every per-line
  minimum matches the worked example.
- **Part 2 sample**: joined barcode matches the statement's 70-character
  string byte-for-byte; answer `16`, as stated.
- The part 2 bitset core was cross-checked against an O(n²) brute-force
  residue scan on 3000 random barcodes and **all** 1296 length-4 strings
  over the 7-symbol alphabet — identical results everywhere.
- Final part 2 answer verified constructively: the 1912-slot pattern built
  from the barcode reproduces every legible cell when printed and
  truncated, and `k = 1911` was shown to have a direct colour clash.
- Part 1 total re-derived with the independent part 2 algorithm: `7920`.

## Performance (Python 3.12.3, final input)

Measured with `/usr/bin/time -v`, all runs bounded by `timeout 300`:

| Run | Wall clock | User time | Peak RSS |
| --- | --- | --- | --- |
| `part1.py input.txt` | 0.02 s | 0.00 s | 12 244 KB (~12 MB) |
| `part2.py input.txt` | 0.06 s | 0.05 s | 12 396 KB (~12 MB) |

The interpreter itself accounts for ~12 MB; the part 2 bitmasks for a
20 000-cell barcode add only ~2.5 KB each.

Language-server diagnostics on both scripts: **0 errors, 0 warnings**
(all severities, via pi-lens LSP).
