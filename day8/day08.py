"""Advent of Code 2026, Day 8 -- Word Pass.

The password is generated from a seed by repeated extension: on step ``N`` the
``N`` letters starting at the ``N``th letter are copied, reversed, onto the end
of the word.  Part 1 reads the password straight out of the extended word; part
2 asks for a letter around index 10**14, where materialising the word is out of
the question (it would be ~100 petabytes), so instead every requested position
is walked *backwards* to the seed in a handful of hops.

Run ``python3 day08.py [part] [input]`` to solve and write ``output<part>.txt``.
"""

from __future__ import annotations

import sys
from math import isqrt
from pathlib import Path

PART_TWO_OFFSET = 100_000_000_000_000


def number(fields: dict[str, str], field: str) -> int:
    """Read a decimal field, naming it when the puzzle input is malformed."""
    try:
        return int(fields[field])
    except (KeyError, ValueError) as error:
        raise ValueError(f"missing or non-numeric field {field!r}") from error


def parse(text: str) -> tuple[str, int, int]:
    """Return ``(seed, password start, password length)`` from puzzle text."""
    fields: dict[str, str] = {}
    for line in text.splitlines():
        key, colon, value = line.partition(":")
        if colon:
            fields[key.strip()] = value.strip()
    return (
        fields["Seed"],
        number(fields, "Password start"),
        number(fields, "Password length"),
    )


def length_after(step: int, seed_len: int) -> int:
    """Length of the word after ``step`` extension steps.

    Step ``N`` copies exactly ``N`` letters, so the length is the seed length
    plus a triangular number.
    """
    return seed_len + step * (step + 1) // 2


def extend(seed: str, min_len: int) -> str:
    """Extend ``seed`` until it holds at least ``min_len`` letters."""
    word = seed
    step = 0
    while len(word) < min_len:
        step += 1
        word += word[step - 1 : 2 * step - 1][::-1]
    return word


def solve1(seed: str, start: int, length: int) -> str:
    """Password read directly out of the extended word (1-based ``start``)."""
    word = extend(seed, start + length)
    return word[start - 1 : start - 1 + length]


def step_creating(pos: int, seed_len: int) -> int:
    """Which extension step appended 0-based ``pos`` (0 if the seed holds it).

    ``pos`` was appended by the first step whose word is longer than ``pos``;
    inverting the triangular number with an integer square root lands exactly
    on that step minus one.
    """
    if pos < seed_len:
        return 0
    return (isqrt(8 * (pos - seed_len) + 1) - 1) // 2 + 1


def letter_at(seed: str, pos: int) -> str:
    """The letter at 0-based ``pos`` of the infinitely extended word.

    Step ``N`` writes the reversed block ``seed_or_word[N-1 : 2N-1]`` at
    ``length_after(N-1)``, so ``word[pos] == word[2N - 2 - (pos - prev)]`` for
    the step ``N`` that created ``pos``.  The rewritten index is at most
    ``2N - 2 ~ 2*sqrt(2*pos)``, so positions shrink double-exponentially and
    10**14 needs about six hops.
    """
    step = step_creating(pos, len(seed))
    while step:
        previous = length_after(step - 1, len(seed))
        pos = 2 * step - 2 - (pos - previous)
        step = step_creating(pos, len(seed))
    return seed[pos]


def solve2(seed: str, start: int, length: int) -> str:
    """Password after the security protocol bumps the start by 10**14."""
    first = start - 1 + PART_TWO_OFFSET
    return "".join(letter_at(seed, first + i) for i in range(length))


SOLVERS = {"1": solve1, "2": solve2}


def main(argv: list[str]) -> int:
    """Solve ``part`` (default 1) of ``input`` (default ``input.txt``)."""
    part = argv[0] if argv else "1"
    solver = SOLVERS.get(part)
    if solver is None:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} [1|2] [input]")
    seed, start, length = parse(Path(argv[1] if len(argv) > 1 else "input.txt").read_text())
    answer = solver(seed, start, length)
    destination = Path(f"output{part}.txt")
    destination.write_text(f"{answer}\n")
    print(f"{answer}  ({destination})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
