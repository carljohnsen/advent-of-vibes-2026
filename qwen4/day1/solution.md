# Day 1 — Dusty Shed (Advent of Code)

## Problems

**Part 1** (`part1.txt`): Given a list of container ID numbers, find the
three IDs that appear most often and multiply them together.

**Part 2** (`part2.txt`): Same list — find the three IDs that appear *least*
often and multiply them together.

## Files

| File | Purpose |
| --- | --- |
| `solution1.py` | Part 1 solver (three most common IDs → product) |
| `solution2.py` | Part 2 solver (three least common IDs → product) |
| `input.txt` | Final puzzle input (1995 IDs) |
| `sample.txt` | Example list from the problem statements |
| `expected1.txt` / `expected2.txt` | Expected sample outputs (`186276` / `193050`) |
| `output1.txt` / `output2.txt` | Final answers from `input.txt` |

## Approach

Both solutions are pure standard-library Python 3 (no dependencies):

1. Read the file and split on whitespace; each token becomes an `int`.
   Malformed tokens are rejected with a clear error message instead of a
   traceback (`read_ids`).
2. Count occurrences with `collections.Counter` — a single O(n) pass.
3. Sort the `(id, count)` pairs by frequency, breaking ties by ascending ID
   so results are deterministic:
   - Part 1: `key=lambda item: (-item[1], item[0])`, take the first 3.
   - Part 2: `key=lambda item: (item[1], item[0])`, take the first 3.
4. Multiply the three selected IDs with `math.prod` and print.

Complexity: O(n) counting + O(k log k) sorting over the k distinct IDs —
trivial for the 1995-line input.

## Validation

Each solution was run against `sample.txt` and diffed against the expected
output from the problem statements:

- Part 1 sample → `186276` ✓ (matches `expected1.txt`)
- Part 2 sample → `193050` ✓ (matches `expected2.txt`)

The final answers were also cross-checked independently:

- Part 1: top count tiers in `input.txt` are 7, 6, 6 → IDs `890`, `267`,
  `768` (the two count-6 IDs are the only ones at that tier, so the top
  three are unambiguous). `890 × 267 × 768 = 182499840`.
- Part 2: bottom tiers are 1, 1, 2 (then jumps to 3) → IDs `224`, `657`,
  `938` (unambiguous). `224 × 657 × 938 = 138043584`.

No boundary ties exist in the final input, so the tie-break rule does not
affect the answers.

## Results

| Part | Answer | Output file |
| --- | --- | --- |
| 1 | `182499840` | `output1.txt` |
| 2 | `138043584` | `output2.txt` |

## Performance

Measured on this machine with Python 3.12.3, input of 1995 IDs
(`/usr/bin/time -v`, 5 runs each; all runs well under the 5-minute bound):

| Solution | Wall clock (end-to-end) | Peak memory (max RSS) | Pure compute* |
| --- | --- | --- | --- |
| `solution1.py` | ~0.01 s | ~12.1 MB | ~0.107 ms |
| `solution2.py` | ~0.01 s | ~12.1 MB | ~0.106 ms |

\* Excludes interpreter startup, which dominates the end-to-end wall clock;
measured by averaging 2000 in-process calls to the solver function.