# Day 8 — Word Pass: Solution

## The problem

The Elves generate a password from a seed by repeatedly extending a string:
**step `n`** takes the `n` letters starting at the `n`th letter of the current
string (1-based), reverses them, and appends them to the end.

- **Part 1:** read `length` letters starting at position `start` once the
  string is long enough.
- **Part 2:** `start` gains an extra `100 000 000 000 000`, so the string can
  never be materialised (~10¹⁴ letters).

Input (`input.txt`): seed `qkbfmvhp`, password start `1453`, password length `16`.

## Part 1 — direct simulation (`solve1.py`)

The string only needs to reach position `1453 + 16 - 1 = 1468`, i.e. about
54 steps (after `n` steps the length is `len(seed) + n(n+1)/2`). So the
elegant solution is a faithful simulation:

```python
letters.extend(reversed(letters[n - 1 : 2 * n - 1]))
```

extend until long enough, then slice `[start-1 : start+length-1]`.

**Answer (`output1.txt`):** `fqphvmkbmfbhvmfq`

## Part 2 — tracing positions backwards (`solve2.py`)

Building the string is impossible, but we never need to: we trace the
*position* of each password letter back through the steps.

Facts:

1. After `n` steps the string holds `L(n) = len(seed) + n(n+1)/2` letters.
2. Step `n` appends the reverse of letters `n..2n-1`, so a letter at position
   `q` with `L(n-1) < q <= L(n)` was appended by step `n` and came from
   position `2n + L(n-1) - q` of the previous string.
3. Letters at positions `<= L(n-1)` are untouched by step `n`, so we can skip
   directly to the next step that actually appended the position.

The loop:

```python
while q > base:
    n = (isqrt(8 * (q - base) + 1) - 1) // 2   # smallest n with L(n) >= q
    if n * (n + 1) // 2 < q - base:
        n += 1
    q = 2 * n + base + (n - 1) * n // 2 - q    # undo the append
return seed[q - 1]
```

Each iteration maps `q` to at most `2n` while `n` collapses to ~`sqrt(2q)`,
so even a position ~10¹⁴ deep is resolved in about six arithmetic steps
(`isqrt` for the exact integer square root — no floats involved).

**Answer (`output2.txt`):** `mkbqphhbfmkbqpmv`

## Validation

Samples from the problem statements (`sample1.txt`, `sample2.txt`; seed
`abcde`, start 60, length 8):

| Check | Expected | Result |
|---|---|---|
| Part 1 sample password | `dceacbed` | ✓ |
| Part 2 sample password (start + 10¹⁴) | `edebcaac` | ✓ |
| Step diagram, 3 steps | `abcdeacbedc` | ✓ |
| Step diagram, 11 steps (71 letters) | matches statement | ✓ |

Additional cross-checks (`test.py`, all passing):

- The part-2 tracer `letter_at` agrees with a brute-force string build for
  **every** position `1..20108` of an extension of the real seed `qkbfmvhp`.
- `output2.txt` was independently reproduced by a naive one-step-at-a-time
  descent (~1.4 × 10⁷ iterations, no jump optimisation): identical result.

## Performance (final input, best of 3 runs)

| Measure | Part 1 (`solve1.py`) | Part 2 (`solve2.py`) |
|---|---|---|
| Wall clock | 8 ms | 9 ms |
| Peak memory (RSS) | 10 572 KB (~10.3 MB) | 10 756 KB (~10.5 MB) |

(Both dominated by Python interpreter start-up; the algorithms themselves are
instantaneous. `test.py` — samples plus the 20 108-position cross-check —
runs in 18 ms.)

Language-server diagnostics: clean — 0 errors, 0 warnings (two info-level
path-traversal advisories remain on the CLI argument `open()`, which is
inherent to a script that takes an input path).

## Files

| File | Purpose |
|---|---|
| `solve1.py` | Part 1 solution (simulation) |
| `solve2.py` | Part 2 solution (position tracing) |
| `sample1.txt` / `sample2.txt` | Sample inputs from the problem statements |
| `test.py` | Sample validation + brute-force cross-check |
| `output1.txt` / `output2.txt` | Final answers for the real input |
