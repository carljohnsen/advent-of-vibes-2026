# Day 7: Lava Flows — solution notes

## Problem

Location instructions of three kinds pin down coordinates:

| Instruction                     | Meaning              |
| ------------------------------- | -------------------- |
| `X is at a,b`                   | `X = (a, b)`         |
| `Y is d1,d2 from X`             | `Y = X + (d1, d2)`   |
| `Z is between X and Y`          | `Z = (X + Y) / 2`    |

The input mixes in unrelated instructions; many form one big
underconstrained web. **Part 1:** where is `SHOVEL`? **Part 2:** where is `X`?

## Approach (`solve.py`)

Every instruction is a *linear* constraint over the two (independent) axes,
with integer/rational coefficients. The solver is two-phase and pure Python:

1. **Unit propagation.** Repeatedly apply any constraint that can now fix a
   location — usable in either direction (`Y is d from X` also gives
   `X = Y − d`; two of any `between` triple fix the third) — until nothing
   moves. This settles 293 of the 825 instructions' locations, including
   `SHOVEL`, and reports contradicting duplicate definitions (the input has
   193 names defined twice; **0 contradictions** were found).
2. **Gauss-Jordan over exact `Fraction`s.** `X` is never defined directly —
   it appears only in `JQ is between X and TKVK`, paired with
   `JQ is between GBJ and TKVK`, and `TKVK` is never defined anywhere.
   Propagation stalls on this rank-deficient remainder, so the remaining
   coupled constraints are solved exactly. `X`'s row in reduced echelon form
   turns out free of any free parameters: `X` is forced (the free parameters
   absorb `TKVK` and `JQ`).

## Answers

| Part | Location | Coordinates      |
| ---- | -------- | ---------------- |
| 1    | `SHOVEL` | **`17845,13930`** |
| 2    | `X`      | **`11957,19491`** |

in `output1.txt` / `output2.txt`.

## Validation

- `run_samples.sh` checks the worked example from the problem statement
  (`sample1.txt` → SHOVEL `10185,13797`) and a part-2-shaped sample
  (`sample2.txt` → X `4430,779`). Both **PASS**.
- `verify.py` is an independent certificate: it rebuilds the *entire* linear
  system from the raw input, row-reduces it exactly, assigns the 114 free
  parameters to 0, and confirms that (a) `X`'s pivot row has no free
  parameter, and (b) **all 825/825 instructions hold** under the resulting
  full assignment. Exit code 0.
- Part 1 needs no extra argument: `SHOVEL` is fully determined by
  propagation alone (0 contradictions along its chain).

## Runtime & memory (`/usr/bin/time -v`, python 3.12)

| Run                       | Wall clock | Max RSS |
| ------------------------- | ---------- | ------- |
| Part 1 (`SHOVEL`)         | 0.01 s     | 13.1 MiB |
| Part 2 (`X`)              | 2.18 s     | 31.6 MiB |
| Full-system verification  | 1.03 s     | 30.9 MiB |

The part-2 Gauss-Jordan (532 constraints × 646 unknowns, both axes) dominates
the wall clock; everything else is milliseconds.

## Files

| File                 | Purpose                                        |
| -------------------- | ---------------------------------------------- |
| `solve.py`           | the solver (`python3 solve.py [input] [NAME]`) |
| `run_samples.sh`     | sample validation                              |
| `sample1.txt`, `sample2.txt` (+ `.expected`) | sample inputs & expected outputs |
| `verify.py`          | independent full-system certificate            |
| `output1.txt`, `output2.txt` | final answers                          |
