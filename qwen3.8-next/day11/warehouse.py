"""Day 11: Sprawling Warehouse -- the warehouse logistics software as a tiny interpreter.

The whole language is a single register, ``acc``, and two shapes of assignment::

    acc = acc + X            acc += X
    acc = X - acc            acc  = X - acc

either of which may carry a guard, ``if acc < Y`` or ``if acc > Y``, that makes
the instruction decline to run and leave the accumulator alone.

The one observation that pays for both parts: every shape is a bijection on the
integers, so going backwards through a program is as easy as going forwards.
A value ``w`` survives an instruction either because the instruction *ran* on
the unique value that maps to ``w``, or because it *stood aside* and ``w`` was
already there -- exactly one of those two routes is open per starting value,
and a guard decides which.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

ITEM = 2026  # the official North Pole hard copy of pi

SYNTAX = re.compile(
    r"acc = (?:(?P<add>acc) \+ (?P<shift>-?\d+)|(?P<mirror>-?\d+) - acc)"
    r"(?: if acc (?P<test>[<>]) (?P<limit>-?\d+))?\s*$"
)


class Instruction(NamedTuple):
    """One line of the software: ``acc = acc + X`` or ``acc = X - acc``.

    ``add`` picks the shape, ``x`` is its operand, and a guard is a ``limit``
    plus ``less`` saying whether the test is ``acc < limit`` or ``acc > limit``.
    An unconditional instruction has no guard at all.
    """

    x: int
    add: bool
    limit: int | None = None
    less: bool = True

    @classmethod
    def parse(cls, line: str) -> Instruction:
        """Read one source line; ``ValueError`` names it if it does not parse."""
        fields = SYNTAX.fullmatch(line.strip())
        if fields is None:
            raise ValueError(f"malformed instruction: {line!r}")
        shift, mirror, limit, test = fields["shift"], fields["mirror"], fields["limit"], fields["test"]
        try:
            return cls(
                x=int(shift if shift is not None else mirror),
                add=shift is not None,
                limit=None if limit is None else int(limit),
                less=test != ">",
            )
        except ValueError as unparseable:  # unreachable: the grammar already guarantees digits
            raise ValueError(f"malformed instruction: {line!r}") from unparseable

    def triggers(self, acc: int) -> bool:
        """Whether the instruction runs on ``acc`` -- an unguarded one always does."""
        return self.limit is None or (acc < self.limit if self.less else acc > self.limit)

    def apply(self, acc: int) -> int:
        """What the accumulator holds after this instruction runs on ``acc``."""
        return acc + self.x if self.add else self.x - acc

    def undo(self, want: int) -> int:
        """The one accumulator value this instruction would have had to start from."""
        return want - self.x if self.add else self.x - want

    def preimages(self, want: int) -> tuple[int, ...]:
        """Every accumulator value this instruction turns into ``want``.

        ``want`` is reached either by running, from ``undo(want)``, or by being
        skipped, from ``want`` itself; each route counts only if the guard
        agrees with the route, so a guarded instruction has one, one, or two
        predecessors and an unguarded one exactly the single ``undo(want)``.
        """
        routes = ((self.undo(want), self.triggers(self.undo(want))), (want, not self.triggers(want)))
        return tuple(value for value, open_ in routes if open_)


def parse_program(text: str) -> list[Instruction]:
    """The software in ``text``, blank lines ignored, first bad line named."""
    program = []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip():
            try:
                program.append(Instruction.parse(line))
            except ValueError as bad:
                raise ValueError(f"line {number}: {bad}") from bad
    return program


def load_program(path: Path) -> list[Instruction]:
    """The software stored in ``path``."""
    return parse_program(path.read_text(encoding="utf-8"))


def run(program: Sequence[Instruction], acc: int) -> int:
    """Run the software top to bottom starting from ``acc``."""
    for instruction in program:
        if instruction.triggers(acc):
            acc = instruction.apply(acc)
    return acc


def locations(program: Sequence[Instruction], want: int) -> set[int]:
    """Every starting value the software ends up reporting as ``want``.

    Trace the wanted value backwards, instruction by instruction, keeping the
    set of values that each earlier instruction had to leave behind.
    """
    wanted = {want}
    for instruction in reversed(program):
        wanted = {was for want in wanted for was in instruction.preimages(want)}
    return wanted
