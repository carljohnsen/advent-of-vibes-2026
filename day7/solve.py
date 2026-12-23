#!/usr/bin/env python3
"""Day 7: Lava Flows — find the SHOVEL (part 1) and the barrel X (part 2).

Every instruction is a linear constraint relating positions:

    NAME is at X,Y              NAME = (X, Y)
    NAME is DX,DY from SRC      NAME = SRC + (DX, DY)
    NAME is between P and Q     NAME = (P + Q) / 2

The solver first propagates constraints (in either direction, which already
unravels the sample and part 1), then, if the target is still unknown,
solves the remaining coupled constraints exactly with Gauss-Jordan
elimination over rationals — part 2 needs this, since `X is between ...`
only appears in a rank-deficient pair of equations.  The two axes are
independent, so the elimination runs once per axis.

Usage: python3 solve.py [input-file [location]]   (default: input.txt SHOVEL)
"""

from __future__ import annotations

import re
import sys
from collections.abc import Iterable
from fractions import Fraction
from typing import NamedTuple

INSTRUCTION = re.compile(
    r"([A-Z]+) is "
    r"(?:at (-?\d+),(-?\d+)"
    r"|([+-]\d+),([+-]\d+) from ([A-Z]+)"
    r"|between ([A-Z]+) and ([A-Z]+))"
)


class At(NamedTuple):  # NAME is at X,Y
    name: str
    point: tuple[int, int]


class Offset(NamedTuple):  # NAME is DX,DY from SRC
    name: str
    delta: tuple[int, int]
    src: str


class Between(NamedTuple):  # NAME is between P and Q
    name: str
    left: str
    right: str


Constraint = At | Offset | Between


def number(token: str) -> int:
    """Convert a regex-validated numeric token."""
    try:
        return int(token)
    except ValueError as exc:  # pragma: no cover — the regex admits digits only
        raise ValueError(f"bad number {token!r}") from exc


def parse(text: str) -> list[Constraint]:
    """Parse instructions into linear constraints."""
    out: list[Constraint] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        m = INSTRUCTION.fullmatch(line)
        if not m:
            raise ValueError(f"unparsable instruction: {line!r}")
        n, x, y, dx, dy, src, left, right = m.groups()
        if x is not None:
            out.append(At(n, (number(x), number(y))))
        elif dx is not None:
            out.append(Offset(n, (number(dx), number(dy)), src))
        else:
            out.append(Between(n, left, right))
    return out


def variables(c: Constraint) -> set[str]:
    """The location names a constraint links."""
    if isinstance(c, Offset):
        return {c.name, c.src}
    if isinstance(c, Between):
        return {c.name, c.left, c.right}
    return {c.name}


def propagate(
    cons: Iterable[Constraint],
) -> tuple[dict[str, tuple[Fraction, Fraction]], list[Constraint], list[Constraint]]:
    """Fix positions by unit propagation until nothing more moves.

    Returns (known positions, unsolved constraints, contradicting constraints).
    """
    known: dict[str, tuple[Fraction, Fraction]] = {}
    contradictions: list[Constraint] = []

    def assign(where: str, point: tuple[Fraction, Fraction], c: Constraint) -> None:
        if where not in known:
            known[where] = point
        elif known[where] != point:
            contradictions.append(c)

    pending = list(cons)
    while True:
        rest, settled = [], len(known)
        for c in pending:
            if isinstance(c, At):
                assign(c.name, (Fraction(c.point[0]), Fraction(c.point[1])), c)
            elif isinstance(c, Offset):
                if c.src in known:
                    dx, dy = c.delta
                    assign(c.name, (known[c.src][0] + dx, known[c.src][1] + dy), c)
                elif c.name in known:  # usable backwards too
                    dx, dy = c.delta
                    assign(c.src, (known[c.name][0] - dx, known[c.name][1] - dy), c)
                else:
                    rest.append(c)
            elif c.name in known and c.left in known:  # Between: two of three fix the third
                assign(c.right, (2 * known[c.name][0] - known[c.left][0],
                                  2 * known[c.name][1] - known[c.left][1]), c)
            elif c.name in known and c.right in known:
                assign(c.left, (2 * known[c.name][0] - known[c.right][0],
                                 2 * known[c.name][1] - known[c.right][1]), c)
            elif c.left in known and c.right in known:
                assign(c.name, ((known[c.left][0] + known[c.right][0]) / 2,
                                 (known[c.left][1] + known[c.right][1]) / 2), c)
            else:
                rest.append(c)
        if len(known) == settled:  # fixpoint
            return known, rest, contradictions
        pending = rest


def equation(c: Constraint, axis: int) -> tuple[list[tuple[str, Fraction]], Fraction]:
    """Write a constraint as the linear form  sum(coef * position[axis]) = rhs."""
    if isinstance(c, At):
        return [(c.name, Fraction(1))], Fraction(c.point[axis])
    if isinstance(c, Offset):
        return [(c.name, Fraction(1)), (c.src, Fraction(-1))], Fraction(c.delta[axis])
    return ([(c.name, Fraction(2)), (c.left, Fraction(-1)), (c.right, Fraction(-1))],
            Fraction(0))


def eliminate(cons: list[Constraint], axis: int, target: str,
              known: dict[str, tuple[Fraction, Fraction]]) -> Fraction | None:
    """Solve the remaining linear system for `target` on one axis.

    Names already fixed by propagation fold into the right-hand side.
    Returns the exact value, or None if it is not uniquely determined.
    """
    terms = {n for c in cons for n, _ in equation(c, axis)[0]}
    names = sorted(terms - known.keys())
    if target not in names:
        return None
    idx = {n: i for i, n in enumerate(names)}
    m = len(idx)

    # Rows of [coefficient per unknown ..., right-hand side].
    rows: list[list[Fraction]] = []
    for c in cons:
        row = [Fraction(0)] * (m + 1)
        terms, rhs = equation(c, axis)
        for n, coef in terms:
            if n in idx:
                row[idx[n]] += coef
            else:
                rhs -= coef * known[n][axis]
        if any(row[:m]):
            row[m] = rhs
            rows.append(row)

    pivots: list[tuple[int, int]] = []  # (row index, pivot column)
    for col in range(m):
        top = len(pivots)
        p = next((r for r in range(top, len(rows)) if rows[r][col]), None)
        if p is None:
            continue
        rows[top], rows[p] = rows[p], rows[top]
        for r in range(len(rows)):  # Gauss-Jordan: clear the whole column
            if r != top and rows[r][col]:
                f = rows[r][col] / rows[top][col]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[top], strict=True)]
        pivots.append((top, col))

    hit = next(((r, col) for r, col in pivots if col == idx[target]), None)
    if hit is None:
        return None
    top, col = hit
    row = rows[top]
    if any(row[j] for j in range(m) if j != col):  # depends on a free variable
        return None
    return row[m] / row[col]


def position(text: str, target: str) -> tuple[int, int]:
    """Locate `target` exactly, printing diagnostics to stderr."""
    known, rest, conflicts = propagate(parse(text))
    print(f"propagated {len(known)} locations, {len(rest)} constraints unresolved, "
          f"{len(conflicts)} contradictions", file=sys.stderr)
    if target in known:
        x, y = known[target]
    else:
        # The target lives in a small coupled remainder: solve it exactly.
        comp, pool, seed, changed = [], rest, {target}, True
        while changed:
            changed, keep = False, []
            for c in pool:
                if variables(c) & seed:
                    comp.append(c)
                    seed |= variables(c)
                    changed = True
                else:
                    keep.append(c)
            pool = keep
        print(f"solving remainder of {len(comp)} constraints in {len(seed)} unknowns",
              file=sys.stderr)
        x, y = eliminate(comp, 0, target, known), eliminate(comp, 1, target, known)
        if x is None or y is None:
            raise SystemExit(f"{target} is not uniquely determined")
    if x.denominator != 1 or y.denominator != 1:
        raise SystemExit(f"{target} is not on integer coordinates: {x}, {y}")
    return x.numerator, y.numerator


def main(argv: list[str]) -> None:
    path = argv[1] if len(argv) > 1 else "input.txt"
    target = argv[2] if len(argv) > 2 else "SHOVEL"
    try:
        with open(path) as f:
            text = f.read()
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc}") from None
    x, y = position(text, target)
    print(f"{x},{y}")


if __name__ == "__main__":
    main(sys.argv)
