# Day 2: Fulminating Farmland — solution notes

Puzzle input: `input.txt` — a single line, **1066 instructions** over the
alphabet `r o v b y` (no `g`: some keys on the Elves' keyboard are broken).

| part | answer | file |
| --- | --- | --- |
| 1 | `3880` | `output1.txt` |
| 2 | `6391` | `output2.txt` |

## The one idea both parts share

The waypoints are the infinite periodic string `roygbv…`, so a waypoint is
fully described by its colour index `i = position % 6` in `CYCLE = "roygbv"`.
"Go to the *very next* waypoint of colour `d` from colour `c`" is then just
modular arithmetic — the wait for the next `d`, wrapping to a full lap when
`d == c`:

```python
def hop(from_colour, to_colour) -> int:
    return (CYCLE.index(to_colour) - CYCLE.index(from_colour)) % N or N
```

`x % 6 or 6` is the whole trick: `%` yields `0` for the colour we are already
on, and `or` turns that into a full cycle of `6`. No bookkeeping of absolute
positions is needed anywhere, because the colour the robot lands on *is* the
instruction it just read.

## Part 1 — `solution1.py` (answer 3880)

Sum the hops between each consecutive pair of colours, with the program
prefixed by the starting red waypoint. Zipping the program against its own
tail-prefixed copy walks every adjacent pair, including the initial `r →` hop:

```python
def travelled(program: str) -> int:
    return sum(map(hop, "r" + program, program))
```

One pass, O(n) time, O(1) extra space. Average hop on the real input is
`3880 / 1066 ≈ 3.64`, close to the `3.5` expected of a uniformly random
program — the input looks random, as advertised.

## Part 2 — `solution2.py` (answer 6391)

The Elves' rule is a prescribed greedy: before every move, take the colour
still in hand that moves the robot furthest. Ties cannot happen — `hop` is a
bijection from the six colours to the six distances `1..6`, so the furthest
move is always unique, and the greedy is deterministic.

Rather than sorting, the candidates are *generated* in decreasing hop order.
Since `CYCLE[(i + k) % 6]` sits exactly `k` waypoints ahead of index `i`,
counting `k` down from `6` emits the best option first, and the first one that
is still available is the move to make:

```python
def candidates(here, pool):
    start = CYCLE.index(here)
    for hop in range(N, 0, -1):
        colour = CYCLE[(start + hop) % N]
        if pool[colour]:
            yield colour, hop
```

`plan()` drives that: it keeps a `Counter` of unused instructions, takes the
first available candidate each step, and yields `(colour, hop)` pairs. The two
questions the puzzle asks are then cheap projections of the same plan —
`rearranged()` joins the colours, `travelled()` sums the hops. O(6n) time,
O(1) extra space (the pool holds six colours and the plan is streamed).

Two structural facts confirm the answer is sane:

- `Counter(rearranged(program)) == Counter(program)` — the plan really is a
  re-ordering, not a rewrite.
- The hop histogram on the real input is `{6: 1062, 5: 3, 4: 1}` — i.e.
  `1062*6 + 3*5 + 4 = 6391`, only 5 short of the absolute ceiling of
  `6 * 1066 = 6396`. Makes sense: once the robot is on a colour it is nearly
  always still holding an identical instruction, so nearly every hop is a
  full lap.

## Sample validation

`samples1.txt` / `samples2.txt` hold every example quoted in the two problem
statements as `<program> <expected distance>` pairs; `check.py` runs them all
and additionally asserts the two re-orderings the text names explicitly
(`rybryb → rrbbyy`, `vrvbvg → rvvvbg`). `python3 check.py` → **10 / 10 PASS**,
exit 0:

```
part 1: obbvb 16, roygbv 11, vbgyor 30, vvvvvv 35
part 2: rybryb 32, vrvbvg 33, groovyyoyo 55, roygbvroygbvroygbv 103
re-orderings: rybryb -> rrbbyy, vrvbvg -> rvvvbg
```

Both parts were then differentially tested against a deliberately naive
independent model — a literal `"roygbv" * k` track with `str.index` to find the
next waypoint, and for part 2 a brute-force `max()` over the multiset with
`list.remove` — over the real input plus **4000 random programs** of length
1–12: **0 mismatches**.

## Usage

```sh
python3 solution1.py < input.txt   # 3880
python3 solution2.py < input.txt   # 6391
python3 solution1.py obbvb         # 16   (a program may also be given as argv)
python3 check.py                   # validate the samples
```

Pure standard library only (`sys`, `collections`, `collections.abc`); no
third-party imports, no file writes, and everything is contained in this
directory.

## Performance

Measured on the real 1066-byte input — Linux 5.15 (WSL2), AMD Ryzen 7 9800X3D,
Python 3.12.3, page cache warm.

**Whole-process** (`/usr/bin/time`, 100 consecutive invocations piped from
`input.txt`; essentially all of it is CPython start-up):

| part | wall clock per invocation | peak RSS |
| --- | --- | --- |
| 1 | 0.76 s / 100 = **7.6 ms** | **10 380 kB ≈ 10.1 MiB** |
| 2 | 0.82 s / 100 = **8.2 ms** | **10 480 kB ≈ 10.2 MiB** |

`subprocess` timing over 20 runs agrees: part 1 median 7.6 ms (min 7.4, max
8.0), part 2 median 8.2 ms (min 7.9, max 9.3).

**The algorithm alone** (`timeit`, best of 15 × 200 iterations, in-process, so
start-up excluded):

| what | per call | `tracemalloc` peak |
| --- | --- | --- |
| `solution1.travelled` | **99.1 µs** | 1.25 KiB |
| `solution2.travelled` | **408.6 µs** | 1.05 KiB |
| `solution2.rearranged` | 406.4 µs | 9.88 KiB |

So the real work is ~0.1 ms (part 1) and ~0.4 ms (part 2) — the peak heap the
solutions themselves allocate is ~1 KiB, because the plan is streamed and never
materialised; only `rearranged()`, which builds a 1066-character string, needs
more (~10 KiB). The ~10 MiB RSS of a process is CPython's own baseline: a bare
`python3 -c pass` peaks at 9.9 MiB here, so the puzzle adds under 0.5 MiB.

Scaling: both are O(n) in program length. Extrapolating the measured rates,
part 1 sustains ~10.7 M instructions/second and part 2 ~2.6 M/second, i.e. a
100 MB program would take ~10 s and ~40 s respectively at flat memory.
