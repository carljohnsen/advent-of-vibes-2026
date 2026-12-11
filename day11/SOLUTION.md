# Day 11: Sprawling Warehouse — solution notes

Puzzle input: `input.txt` — the warehouse logistics software as **174 instructions**
over a single register (`105` of the `acc = acc + X` shape, `69` of the
`acc = X - acc` shape, `89` of them guarded by `if acc < Y` / `if acc > Y`),
with operands up to ±7.8 × 10¹³.

| part | answer | file |
| --- | --- | --- |
| 1 | `6106578` | `output1.txt` |
| 2 | `135267916605056` | `output2.txt` |

## The one idea both parts share

Both instructions are **bijections on the integers** — `acc ↦ acc + X` and
`acc ↦ X - acc` each have exactly one preimage for every destination — so
walking the program *backwards* from a wanted value is no harder than walking
it forwards. A value `w` sitting after an instruction got there by exactly one
of two routes:

- the instruction **ran**, from the single value `undo(w)` (`w - X`, or `X - w`);
- the instruction **declined** — its guard failed — and `w` was already there.

A guard decides which route is open, and it tests the value the instruction
*started* from, not the one it leaves. `warehouse.py` holds that one idea as
`Instruction.triggers` / `apply` / `undo` / `preimages`, and part 1 and part 2
are then the same walk in two directions.

## Part 1 — `solution1.py` (answer 6106578)

Feed item `2026` in and read the location ID out: start `acc` at `ITEM` and
execute all 174 instructions in order.

```python
def location(path: Path) -> int:
    """Where the software in ``path`` says the hard copy of pi is stored."""
    return run(load_program(path), ITEM)
```

O(n) time, O(1) space, one pass, no branching beyond the guard test. The
parsing lives in `warehouse.py` so that both parts — and the tests — read the
same program with the same grammar.

## Part 2 — `solution2.py` (answer 135267916605056)

Now the software is a function of the *location ID*, so the question is
"how many inputs land on `2026`" — the whole preimage set of a 174-instruction
program, and the integers are unbounded in both directions.

**The naive walk, and why it dies.** `warehouse.locations` does the obvious
thing: keep a `set` of ints and replace each by its one or two preimages at
every step. Since each value spawns at most two, the set at most doubles per
instruction. Measured on the real software it reaches **6,589,718 individual
values after 78 of the 174 backward steps** and no longer finishes inside a
minute. The answer is `1.35 × 10¹⁴` location IDs, so a set of singletons is not
merely slow — it is ~4.6 PB of memory.

**The fix: carry runs of neighbours, not values.** A *run* `[lo, hi]` stands for
every integer between its ends, and a *span* is an ascending tuple of disjoint,
non-touching runs. That is exact, not an approximation, because every operation
the language can perform maps runs to runs:

| operation on a span | what it does to each run |
| --- | --- |
| `shift(span, by)` | `acc + X` backwards — slide: `(lo+by, hi+by)` |
| `negate(span)` | `X - acc` backwards — reflect: `(-hi, -lo)`, re-reversed |
| `at_most` / `at_least` | a guard — clip every run at one threshold |
| `unite(left, right)` | union of the two routes — re-knit touching runs |

So one backward step is three comprehensions and a merge, and it costs a run,
not a value. `preimages` is the whole step:

```python
def preimages(span: Span, instruction: Instruction) -> Span:
    """Every value this instruction turns into a value of ``span``."""
    return unite(undo(ran(span, instruction), instruction), declined(span, instruction))
```

The one subtlety is which destinations are reachable *by running*, since the
guard is evaluated on the value before the operation. Solving the guard for the
preimage gives a single threshold per instruction, and the direction of the cut
follows from whether the shape flips the number line:

```python
edge = instruction.limit + instruction.x if instruction.add else instruction.x - instruction.limit
below = instruction.add == instruction.less        # a flip turns "below" into "above"
return at_most(span, edge - 1) if below else at_least(span, edge + 1)
```

`acc < Y` with `acc + X` reaches destinations below `Y + X`; with `X - acc` it
reaches those above `X - Y`; `acc > Y` reverses both; an unguarded instruction
reaches everywhere. `declined` is the complementary half — the values a failed
guard simply left alone — and the two halves are unioned, which is where runs
knit together into longer runs.

**What the answer looks like.** `135,267,916,605,056` location IDs live in just
**62,342 runs** — an average of 2.17 billion neighbours each, longest run
`4,318,960,296`, from `-78,011,799,954,348` to `76,687,302,436,901`, with a
smallest gap of 11,498,654 between runs. The backward walk never gets big
either, because the software's magnitudes shrink as it goes: the span is a
single run for the first 110 backward steps, then branches `11` → `189` →
`10,832` → `62,342` at steps 120 / 140 / 160 / 174. On the sample program the
40 IDs arrive as `19` runs, so the interval machinery is exercised rather than
merely tolerated — the sample's own structure (a run like `421..424`) is what
the run arithmetic exists to express.

## Sample validation

`samples1.txt` / `samples2.txt` hold the examples quoted in the two problem
statements (the sample software's `2026 → 3545`, and its 40 location IDs), and
`sample.txt` is the 12-instruction example software itself. `python3 check.py`
→ **10/10 PASS, 4/4 checks**, exit 0 in 3.2 s:

```
  PASS  item 2026 -> location: got 3545, want 3545
  PASS  11 through the two shapes: got 85, want 85
  PASS  guarded add from 90, twice: got 100, want 100
  PASS  sample location ID count: got 40, want 40
  PASS  sample location IDs   (all 40, exactly)
  PASS  sample splits into runs, not one: got True, want True
  PASS  unguarded software has one location: got {11}, want {11}
  PASS  400 random programs agree: got True, want True
  PASS  all 124,684 run ends really report 2026: got [], want []
  PASS  no neighbour of a run reports 2026: got [], want []
```

Beyond the samples:

- the two worked micro-examples from the prose: `acc = acc + -3` then
  `acc = 93 - acc` takes `11 → 85`, and `acc = acc + 10 if acc < 100` run twice
  from `90` stops at `100` (the guard is checked before the add);
- a **randomized differential test**: `400` generated programs (1–12
  instructions, both shapes, guarded and unguarded at random, small operands)
  run through the interval walk of `solution2` *and* the value-by-value walk of
  `warehouse.locations` — the two share nothing but the instruction table, and
  every one agrees. The interval walk was also checked against the point set on
  60 prefixes of the real input, up to sets of 6.6 M values;
- **forward verification of the real answer**: all `2 × 62,342` run ends were
  pushed through the software as written — every one reports `2026` — and all
  `2 × 62,342` neighbours just outside the runs were pushed too — not one of
  them does. So the reported runs really are maximal.

## Usage

```sh
python3 solution1.py            # 6106578        (reads input.txt beside the script)
python3 solution2.py            # 135267916605056
python3 solution2.py sample.txt # 40             (a program may also be given as argv)
python3 check.py                # validate the samples
python3 bench.py                # the numbers below
```

Pure standard library only (`re`, `pathlib`, `sys`, `collections.abc`,
`typing`, and `timeit`-free `tracemalloc`/`resource` in the benchmark); no
third-party imports, no file writes, everything contained in this directory.

## Performance

Measured on the real 174-instruction software — Linux/WSL, AMD Ryzen 7 9800X3D,
Python 3.12.3, page cache warm.

**Whole-process** (`/usr/bin/time`, 20 consecutive invocations each):

| part | wall clock per invocation | peak RSS |
| --- | --- | --- |
| 1 | 0.33 s / 20 = **16.5 ms** | **12 724 kB ≈ 12.4 MiB** |
| 2 | 2.96 s / 20 = **148 ms** | **36 692 kB ≈ 35.8 MiB** |

`subprocess` timing over 20 runs agrees: part 1 median 16.3 ms (min 15.6, max
17.3), part 2 median 150.3 ms (min 147.2, max 151.8). A bare `python3 -c pass`
peaks at 10 248 kB here and `import warehouse` at 12 648 kB, so part 1 costs
essentially nothing over the interpreter's own baseline while part 2 adds ~24
MiB of live span.

**The algorithms alone** (`bench.py`, best of 50 in-process runs; heap from a
separate `tracemalloc` run, which costs ~6× on an allocation-heavy workload):

| what | per call | `tracemalloc` peak |
| --- | --- | --- |
| `solution1.location` | **0.162 ms** | 42.6 KiB |
| `solution2.count` | **126 ms** | 20 401 KiB ≈ 20.0 MiB |

So the real work is ~0.2 ms for part 1 and ~0.13 s for part 2. Part 2's memory
is the answer set: `62,342` runs of `20401 KiB / 62342 ≈ 335 B` per run at peak,
i.e. two big Python ints plus the tuple and the intermediate spans the walk
builds. The same answer carried as individual location IDs would need
`135,267,916,605,056 × ~34 B ≈ 4.6 PB` — which is the entire reason the run
representation exists.

Scaling: part 1 is O(n) time, O(1) space. Part 2 is O(n·R) time and O(R) space
where `R` is the widest span the walk reaches; `R` can in principle double per
instruction (that is the naive blow-up), but on this software it stays at
`62,342` because the guards merge runs as fast as the flips split them. Doubling
the number of guarded instructions is what to watch, not the operand sizes —
those are free, since a run is a pair of ints however far apart the ends are.
