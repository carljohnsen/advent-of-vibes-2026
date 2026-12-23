#!/usr/bin/env python3
"""Day 11: Sprawling Warehouse -- part 2.

Which location IDs does the software report as holding item ``ITEM``?

Walk the program backwards from ``ITEM``.  Both shapes of assignment are
bijections on the integers, so a destination has at most one predecessor
through a *run* instruction and one more through an instruction that *declined*
to run -- which means the set of predecessors can at most double per
instruction.  On the real software it would double into the quadrillions, so
the set is carried as runs of neighbours instead of as single values: a span
like ``[412, 416]`` stands for 412, 413, 414, 415 and 416 at once.

That is exact rather than approximate, because every operation in the language
takes runs to runs: adding shifts a run, mirroring ``X - acc`` flips a run, a
guard cuts a span in half at one threshold, and the union of two spans only
knits neighbouring runs together.  The whole solution set turns out to be
62,342 runs of location IDs -- mostly long contiguous blocks -- so the backward
walk stays tiny.
"""

from pathlib import Path
from sys import argv

from warehouse import ITEM, Instruction, load_program

Run = tuple[int, int]  # one inclusive run of neighbours, [lo, hi]
Span = tuple[Run, ...]  # runs ascending, disjoint, and never touching


def shift(span: Span, by: int) -> Span:
    """Every value of ``span`` moved along by ``by``."""
    return tuple((lo + by, hi + by) for lo, hi in span)


def negate(span: Span) -> Span:
    """Every value of ``span`` reflected in zero, back in ascending order."""
    return tuple((-hi, -lo) for lo, hi in reversed(span))


def at_most(span: Span, bound: int) -> Span:
    """The values of ``span`` up to and including ``bound``."""
    return tuple((lo, min(hi, bound)) for lo, hi in span if lo <= bound)


def at_least(span: Span, bound: int) -> Span:
    """The values of ``span`` from ``bound`` upwards."""
    return tuple((max(lo, bound), hi) for lo, hi in span if hi >= bound)


def unite(left: Span, right: Span) -> Span:
    """The values of either span, knitting together runs that touch or overlap."""
    runs: list[Run] = []
    for lo, hi in sorted([*left, *right]):
        if runs and lo <= runs[-1][1] + 1:
            runs[-1] = (runs[-1][0], max(hi, runs[-1][1]))
        else:
            runs.append((lo, hi))
    return tuple(runs)


def undo(span: Span, instruction: Instruction) -> Span:
    """Where the accumulator had to be for this instruction to land in ``span``."""
    return (
        shift(span, -instruction.x)
        if instruction.add
        else shift(negate(span), instruction.x)
    )


def ran(span: Span, instruction: Instruction) -> Span:
    """The part of ``span`` that an instruction *run* could have produced.

    A guard tests the value the instruction started from, not the one it
    leaves, so a destination is only reachable by running when its predecessor
    passes the guard.  ``acc < Y`` lets ``acc + X`` land below ``Y + X`` and
    lets ``X - acc`` land above ``X - Y``; ``acc > Y`` reverses both.  An
    unguarded instruction reaches everywhere.
    """
    if instruction.limit is None:
        return span
    edge = (
        instruction.limit + instruction.x
        if instruction.add
        else instruction.x - instruction.limit
    )
    below = instruction.add == instruction.less
    return at_most(span, edge - 1) if below else at_least(span, edge + 1)


def declined(span: Span, instruction: Instruction) -> Span:
    """The part of ``span`` only an instruction that skipped could have left alone."""
    if instruction.limit is None:
        return ()
    return at_least(span, instruction.limit) if instruction.less else at_most(span, instruction.limit)


def preimages(span: Span, instruction: Instruction) -> Span:
    """Every value this instruction turns into a value of ``span``."""
    return unite(undo(ran(span, instruction), instruction), declined(span, instruction))


def locations(program: list[Instruction], want: int) -> Span:
    """Every starting value the software ends up reporting as ``want``."""
    span: Span = ((want, want),)
    for instruction in reversed(program):
        span = preimages(span, instruction)
    return span


def count(path: Path) -> int:
    """How many location IDs the software in ``path`` reports as holding ``ITEM``."""
    return sum(hi - lo + 1 for lo, hi in locations(load_program(path), ITEM))


def main() -> None:
    """Print how many location IDs the software says hold the hard copy of pi."""
    here = Path(__file__).with_name("input.txt")
    print(count(Path(argv[1]) if len(argv) > 1 else here))


if __name__ == "__main__":
    main()
