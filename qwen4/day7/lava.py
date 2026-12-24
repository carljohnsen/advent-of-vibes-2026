"""Lava Flows (Advent of Vibes 2026, Day 7) — location-instruction solver.

The instructions come in three forms::

    N is at x,y             absolute position of N
    N is dx,dy from M       N = M + (dx, dy)
    N is between P and Q    N = (P + Q) / 2   (exact midpoint)

Each one is read as a linear equation over the locations' coordinates::

    N  is at x,y        ->      N               = (x, y)
    N  is dx,dy from M  ->      N - M           = (dx, dy)
    N  is between P,Q   ->      2*N - P - Q     = (0, 0)

and *every* instruction is treated as true.  The solver then:

1. propagates all forced values from the ``is at`` anchors — an equation
   with exactly one unknown can always be solved for it, in any direction
   (this handles ``from`` and ``between`` alike, forwards and backwards);
2. reduces the remaining equations to a sparse rational system over the
   unknowns and solves it exactly (``fractions.Fraction``) with Gauss-Jordan
   elimination;
3. verifies that the resulting assignment satisfies *every* instruction, so
   an inconsistent input is reported loudly instead of answered;
4. proves the requested location's coordinates are the same in *every*
   solution — values forced by propagation need no test, otherwise a
   null-space test is run — which is what makes the puzzle well posed.

Only the Python standard library is used.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from fractions import Fraction
from typing import NamedTuple

Point = tuple[Fraction, Fraction]
"""A location's coordinates."""

Term = tuple[str, int]
"""One summand ``(location, coefficient)`` of a linear equation."""


class Instr(NamedTuple):
    """One instruction as the linear equation ``sum(coeff * loc) == rhs``."""

    terms: tuple[Term, ...]
    rhs: tuple[int, int]


@dataclass
class Row:
    """A linear equation over unknown columns: ``sum(coef * var) == (x, y)``."""

    coef: dict[int, Fraction] = field(default_factory=dict)
    x: Fraction = Fraction(0)
    y: Fraction = Fraction(0)


_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def _num(m: re.Match[str], group: int, lineno: int) -> int:
    """Convert a regex-matched numeric group; the pattern guarantees digits."""
    try:
        return int(m[group])
    except ValueError as exc:
        raise ValueError(f"line {lineno}: invalid number {m[group]!r}") from exc


def parse(text: str) -> list[Instr]:
    """Parse instruction lines into uniform linear equations."""
    out: list[Instr] = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if m := _AT.match(line):
            terms: tuple[Term, ...] = ((m[1], 1),)
            rhs = (_num(m, 2, lineno), _num(m, 3, lineno))
        elif m := _FROM.match(line):
            terms = ((m[1], 1), (m[4], -1))
            rhs = (_num(m, 2, lineno), _num(m, 3, lineno))
        elif m := _BETWEEN.match(line):
            terms = ((m[1], 2), (m[2], -1), (m[3], -1))
            rhs = (0, 0)
        else:
            raise ValueError(f"line {lineno}: cannot parse {line!r}")
        merged: dict[str, int] = {}
        for name, coeff in terms:
            merged[name] = merged.get(name, 0) + coeff
        out.append(Instr(tuple((n, c) for n, c in merged.items() if c), rhs))
    return out


def propagate(instrs: Sequence[Instr]) -> dict[str, Point]:
    """Solve every equation that has exactly one unknown, repeatedly.

    Each value assigned here is *forced*: it holds in every solution of the
    system, so the result is a partial assignment all solutions agree on.
    """
    known: dict[str, Point] = {}
    while True:
        changed = False
        for ins in instrs:
            unknown = [(name, coeff) for name, coeff in ins.terms if name not in known]
            if len(unknown) != 1:
                continue
            name, coeff = unknown[0]
            x, y = (Fraction(ins.rhs[0]), Fraction(ins.rhs[1]))
            for oname, ocoeff in ins.terms:
                if oname in known:
                    x -= ocoeff * known[oname][0]
                    y -= ocoeff * known[oname][1]
            known[name] = (x / coeff, y / coeff)
            changed = True
        if not changed:
            return known


def rref(rows: list[Row], ncols: int) -> tuple[dict[int, int], int]:
    """Reduce ``rows`` to reduced row echelon form in place.

    Returns ``{column: pivot row}`` and the rank.  Unit coefficients are
    preferred as pivots to keep the arithmetic small; everything is exact.
    """
    pivots: dict[int, int] = {}
    r = 0
    for c in range(ncols):
        piv: int | None = None
        best: Fraction | None = None
        for ri in range(r, len(rows)):
            coeff = rows[ri].coef.get(c)
            if not coeff:
                continue
            if coeff in (1, -1):
                piv = ri
                break
            if best is None or abs(coeff) < best:
                best, piv = abs(coeff), ri
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        row = rows[r]
        pval = row.coef[c]
        if pval != 1:
            for k in row.coef:
                row.coef[k] /= pval
            row.x /= pval
            row.y /= pval
        pivots[c] = r
        for ri in range(len(rows)):
            if ri == r:
                continue
            other = rows[ri]
            f = other.coef.get(c)
            if not f:
                continue
            for k, v in row.coef.items():
                nv = other.coef.get(k)
                nv = -f * v if nv is None else nv - f * v
                if nv == 0:
                    other.coef.pop(k, None)
                else:
                    other.coef[k] = nv
            other.x -= f * row.x
            other.y -= f * row.y
        r += 1
    return pivots, r


def _null_vector(rows: Sequence[Row], pivots: Mapping[int, int], fc: int) -> dict[int, Fraction]:
    """One basis vector of the null space, for free column ``fc``."""
    vec = {fc: Fraction(1)}
    for c, ri in pivots.items():
        coeff = rows[ri].coef.get(fc)
        if coeff:
            vec[c] = -coeff
    return vec


def verify(instrs: Sequence[Instr], full: Mapping[str, Point]) -> None:
    """Check that ``full`` satisfies every instruction; raise otherwise."""
    for ins in instrs:
        x = Fraction(0)
        y = Fraction(0)
        for name, coeff in ins.terms:
            x += coeff * full[name][0]
            y += coeff * full[name][1]
        if (x, y) != (Fraction(ins.rhs[0]), Fraction(ins.rhs[1])):
            raise ValueError("computed positions do not satisfy every instruction")


def _build_rows(
    instrs: Sequence[Instr], known: Mapping[str, Point], col: Mapping[str, int]
) -> list[Row]:
    """Restrict each equation to the unknown columns; known values move to the rhs."""
    rows: list[Row] = []
    for ins in instrs:
        coef: dict[int, Fraction] = {}
        x, y = (Fraction(ins.rhs[0]), Fraction(ins.rhs[1]))
        for tname, tcoeff in ins.terms:
            if tname in col:
                coef[col[tname]] = coef.get(col[tname], Fraction(0)) + tcoeff
            else:
                x -= tcoeff * known[tname][0]
                y -= tcoeff * known[tname][1]
        if not coef:
            if x or y:
                raise ValueError("instructions are inconsistent")
            continue
        rows.append(Row({k: Fraction(v) for k, v in coef.items()}, x, y))
    return rows


def _is_determined(
    rows: Sequence[Row], pivots: Mapping[int, int], free: Sequence[int], c: int
) -> bool:
    """True iff column ``c`` is fixed in every solution (null-space test)."""
    if c in free:
        return False
    return not any(_null_vector(rows, pivots, fc).get(c, Fraction(0)) for fc in free)


def locate(text: str, name: str) -> Point:
    """Return the coordinates of ``name``, proven unique across all solutions.

    Raises ``ValueError`` if the instructions are inconsistent or if the
    location's coordinates are not determined by them.
    """
    instrs = parse(text)
    known = propagate(instrs)

    names = {t[0] for ins in instrs for t in ins.terms}
    if name not in names:
        raise KeyError(f"no instruction mentions {name!r}")
    unknown = sorted(names - known.keys())
    col = {v: i for i, v in enumerate(unknown)}

    rows = _build_rows(instrs, known, col)
    pivots, rank = rref(rows, len(unknown))
    for row in rows[rank:]:
        if row.coef or row.x or row.y:
            raise ValueError("instructions are inconsistent")

    free = [c for c in range(len(unknown)) if c not in pivots]
    full: dict[str, Point] = dict(known)
    for c in free:  # any particular solution works; free variables := 0
        full[unknown[c]] = (Fraction(0), Fraction(0))
    for c, ri in pivots.items():
        full[unknown[c]] = (rows[ri].x, rows[ri].y)
    verify(instrs, full)

    if name in known:
        return known[name]  # forced by a chain of equations from an anchor
    if not _is_determined(rows, pivots, free, col[name]):
        raise ValueError(f"{name}'s coordinates are not uniquely determined")
    return full[name]


def fmt(point: Point) -> str:
    """Render coordinates as ``x,y`` (integral values print without fractions)."""
    return f"{point[0]},{point[1]}"
