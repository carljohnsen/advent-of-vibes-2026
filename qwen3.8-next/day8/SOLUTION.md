# Day 8: Word Pass — solution

Answers for `input.txt` (`Seed: qkbfmvhp`, `Password start: 1453`, `Password length: 16`):

| Part | Password | File |
| --- | --- | --- |
| 1 | `fqphvmkbmfbhvmfq` | `output1.txt` |
| 2 | `mkbqphhbfmkbqpmv` | `output2.txt` |

Pure Python 3.12, no third-party dependencies — only `math.isqrt`, `pathlib`, `time`,
`tracemalloc`, and `collections.abc` from the standard library.

## The rule, precisely

On step `N` (1-based) the word gains `N` letters: the block that starts at the `N`th
letter (1-based) and is `N` letters long, copied to the end **in reverse order**.
Zero-based, that is a one-liner:

```python
word += word[N - 1 : 2 * N - 1][::-1]
```

Since step `N` appends exactly `N` letters, the length after `n` steps is the seed
length plus a triangular number:

```
L(n) = len(seed) + n(n+1)/2
```

## Part 1 — read it out of the word

Extend until the word is at least `start + length` letters long, then slice
(`day08.py:53`, `day08.py:63`). For the real input that is **54 steps** and a word
**1493 letters** long — nothing clever required.

## Part 2 — never build the word

The start becomes `100000000001452` (0-based). Extending that far would need a word of
`100000012392324` letters (≈ 1.0 × 10¹⁴, about a hundred terabytes as one byte per
letter, four times that as a CPython string). Instead of building the word, ask only
for its letters.

Letters are only ever appended, never moved, so every letter was *created* by exactly
one step. If step `N` created position `p` (so `L(N-1) <= p < L(N)`), then `p` is the
`k`-th letter of the reversed block, `k = p - L(N-1)`, and the block was
`word[N-1 : 2N-1]` read backwards:

```
word[p] == word[2N - 2 - (p - L(N-1))]
```

The right-hand index is strictly smaller than `p`, so iterating it walks a position
back to the seed (`day08.py:81`). Because the creating step is `N ≈ √(2p)`, the
rewritten index is at most `2N - 2 ≈ 2√(2p)` — the position shrinks **double-exponentially**:

```
1.0e14 → 2.8e7 → 1.5e4 → 3.5e2 → 53 → 15 → seed
```

Five or six hops per letter, so the whole 16-letter password costs ~90 integer
operations. Finding the creating step in O(1) is the inverse triangular number with an
integer square root (`day08.py:78`):

```python
return (isqrt(8 * (pos - seed_len) + 1) - 1) // 2 + 1
```

**Cost:** part 1 is `O(start + length)` time / `O(start + length)` memory; part 2 is
`O(length · log log start)` time and `O(length)` memory.

## Files

| File | Role |
| --- | --- |
| `day08.py` | the solution: `parse`, `extend`, `solve1`, `letter_at`, `solve2`, `main` |
| `test_day08.py` | 65 pytest cases built from the worked examples |
| `bench.py` | wall-clock and heap measurements |
| `sample_input.txt` | the example input from `part1.txt` (`abcde` / 60 / 8) |
| `sample_output1.txt` | expected part-1 output: `dceacbed` |
| `sample_output2.txt` | expected part-2 output: `edebcaac` |
| `pyproject.toml` | strict pyright + ruff configuration |
| `output1.txt`, `output2.txt` | answers for the real input |

## Validation

* The **full diagram** from `part1.txt` — all 11 intermediate words after steps 1..11 —
  is replayed byte-for-byte by `extend` (`test_extension_reproduces_the_diagram`).
* Both sample passwords match the sample output files end-to-end through the CLI, i.e.
  `diff output1.txt sample_output1.txt` and `diff output2.txt sample_output2.txt` are empty.
* `letter_at` is checked against a **fully materialised** word for every one of its
  ~800 letters, for four different seeds (so the backward map is verified against brute
  force, not just asserted).
* `step_creating`'s closed form is cross-checked against a binary search over
  `L(n)` — a lookup that needs no formula — including offsets of 10¹² and 10¹⁴.
* The real answers were re-derived by a second, independent implementation: part 1 by a
  letter-at-a-time copy loop, part 2 by the bisect lookup. Both agree.
* The real input runs cleanly: `python3 day08.py 1 input.txt` and `... 2 input.txt` both
  exit 0 and write their answer files.

```
$ python3 -m pytest -q
65 passed in 0.03s
```

Static analysis is clean too — `pyright` in `strict` mode reports **0 errors, 0 warnings**
(and no information items), and `ruff check` with `select = ["ALL"]`
(ignoring only docstring/style rules that would conflict with this file layout) reports
`All checks passed!`.

## Performance

Measured on the real input: AMD Ryzen 7 9800X3D, 16 cores, WSL2 kernel 5.15.167.4,
CPython 3.12.3.

### Wall clock

| What | Part 1 | Part 2 |
| --- | --- | --- |
| solve only, best of 200 (`python3 bench.py`) | 43.1 µs | 142.1 µs |
| full CLI run, mean of 20 runs (`python3 day08.py N input.txt`) | 12.4 ms | 12.9 ms |
| full CLI run, `/usr/bin/time -v` | 0.01 s | 0.01 s |

The CLI run is ~99.6% interpreter startup; the password itself costs tens of
microseconds either way. Part 2 is ~3× part 1 only because it maps 16 positions
through ~6 hops each instead of slicing one pre-built string.

### Memory

| What | Part 1 | Part 2 |
| --- | --- | --- |
| heap used by the solve, `tracemalloc` peak | 1.8 KiB | 1.8 KiB |
| process peak RSS, `/usr/bin/time -v` | 12,052 KiB | 12,088 KiB |
| process peak RSS, bare `python3 -c pass` (interpreter baseline) | 10,200 KiB | — |

The solutions themselves allocate under 2 KiB; the ~11.8 MiB of RSS is the CPython
runtime plus `pathlib`. For scale, the naive route part 2 avoids would have needed
≈ 10¹⁴ letters — around 400 TB as CPython strings.

One measurement caveat, recorded so the numbers are not misread: enabling `tracemalloc`
inflates the *measuring process's* own peak RSS to ~316 MiB on CPython 3.12, so peak RSS
here is measured out-of-process with `/usr/bin/time -v`, and `tracemalloc` is used only
for the heap figure.

## Running it

```sh
python3 day08.py 1               # solves part 1 -> output1.txt
python3 day08.py 2               # solves part 2 -> output2.txt
python3 day08.py 1 sample_input.txt   # works on any input file
python3 -m pytest -q             # sample-driven validation
python3 bench.py                 # timing + heap
```
