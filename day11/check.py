#!/usr/bin/env python3
"""Check the Day 11 solutions.

Four kinds of evidence:

1. the samples quoted in the problem statements, in ``sample.txt`` plus
   ``samples1.txt`` and ``samples2.txt``, and the two worked micro-examples
   from the prose of ``part1.txt``;
2. a randomized differential test -- the run-based walk of ``solution2``
   against a value-by-value walk of ``warehouse.locations``, which share no
   code beyond the instruction table;
3. the real software run forwards from the location IDs ``solution2`` reports,
   and from the values just outside them;
4. that the answer for the sample program is a set of runs, not a single run,
   so the interval logic is exercised rather than merely tolerated.
"""

import random
from pathlib import Path

import solution1
import solution2
import warehouse

HERE = Path(__file__).resolve().parent
SPANS = solution2.Span


def report(name: str, got: object, want: object) -> bool:
    """Print one comparison and whether it held."""
    passed = got == want
    print(f"  {'PASS' if passed else 'FAIL'}  {name}: got {got!r}, want {want!r}")
    return passed


def expand(span: SPANS) -> set[int]:
    """The values a span stands for, one by one."""
    return {value for lo, hi in span for value in range(lo, hi + 1)}


def numbers(name: str) -> list[list[int]]:
    """The integer rows of sample file ``name``; comments, blanks and commas ignored."""
    rows = []
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        tokens = line.split("#", 1)[0].replace(",", " ").split()
        try:
            row = [int(token) for token in tokens]
        except ValueError as malformed:
            raise ValueError(f"{name}, line {len(rows) + 1}: {line!r}") from malformed
        if row:
            rows.append(row)
    return rows


def part_one() -> bool:
    """The statement's example program, and the prose's worked micro-examples."""
    sample = warehouse.load_program(HERE / "sample.txt")
    passed = True
    for item, want in numbers("samples1.txt"):
        passed &= report(f"item {item} -> location", warehouse.run(sample, item), want)
    mirror = warehouse.parse_program("acc = acc + -3\nacc = 93 - acc\n")
    passed &= report("11 through the two shapes", warehouse.run(mirror, 11), 85)
    guard = warehouse.parse_program("acc = acc + 10 if acc < 100\n" * 2)
    passed &= report("guarded add from 90, twice", warehouse.run(guard, 90), 100)
    return passed


def part_two() -> bool:
    """The 40 location IDs the statement lists for the example program."""
    sample = warehouse.load_program(HERE / "sample.txt")
    wanted = {id_ for row in numbers("samples2.txt") for id_ in row}
    span = solution2.locations(sample, warehouse.ITEM)
    passed = report("sample location ID count", sum(hi - lo + 1 for lo, hi in span), 40)
    passed &= report("sample location IDs", expand(span), wanted)
    passed &= report("sample splits into runs, not one", len(span) > 1, True)
    mirror = warehouse.parse_program("acc = acc + -3\nacc = 93 - acc\n")
    passed &= report("unguarded software has one location", expand(solution2.locations(mirror, 85)), {11})
    return passed


def random_program(rng: random.Random) -> list[warehouse.Instruction]:
    """A short program of small operands, guarded and unguarded at random."""
    lines = []
    for _ in range(rng.randint(1, 12)):
        operand = rng.randint(-40, 40)
        shape = f"acc = acc + {operand}" if rng.random() < 0.5 else f"acc = {operand} - acc"
        if rng.random() < 0.5:
            shape += f" if acc {'<' if rng.random() < 0.5 else '>'} {rng.randint(-60, 80)}"
        lines.append(shape)
    return warehouse.parse_program("\n".join(lines))


def differential(trials: int, seed: int = 2026) -> bool:
    """Runs must stand for exactly the values a value-by-value walk finds."""
    rng = random.Random(seed)
    for trial in range(trials):
        program = random_program(rng)
        runs, values = expand(solution2.locations(program, warehouse.ITEM)), warehouse.locations(
            program, warehouse.ITEM
        )
        if runs != values:
            print(f"  programs: {program}")
            return report(f"trial {trial}: runs vs values", sorted(runs), sorted(values))
    return report(f"{trials} random programs agree", True, True)


def forwards_from_the_answer(program: list[warehouse.Instruction], span: SPANS) -> bool:
    """Every reported location ID reports the item; the values beside them do not."""
    inside = (value for lo, hi in span for value in (lo, hi))
    outside = (value for lo, hi in span for value in (lo - 1, hi + 1))
    held = [value for value in inside if warehouse.run(program, value) != warehouse.ITEM]
    missed = [value for value in outside if warehouse.run(program, value) == warehouse.ITEM]
    passed = report(f"all {2 * len(span):,} run ends really report 2026", held, [])
    passed &= report("no neighbour of a run reports 2026", missed[:4], [])
    return passed


def main() -> None:
    """Run every check and exit non-zero if any of them failed."""
    program = warehouse.load_program(HERE / "input.txt")
    span = solution2.locations(program, warehouse.ITEM)
    checks = (
        ("part 1 samples", part_one()),
        ("part 2 samples", part_two()),
        ("differential test", differential(400)),
        ("the real answer, forwards", forwards_from_the_answer(program, span)),
    )
    print(f"\n{sum(passed for _, passed in checks)}/{len(checks)} checks passed;")
    print(f"part 1: {solution1.location(HERE / 'input.txt')}")
    print(f"part 2: {solution2.count(HERE / 'input.txt')} location IDs")
    if not all(passed for _, passed in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
