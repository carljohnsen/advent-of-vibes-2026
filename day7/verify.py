#!/usr/bin/env python3
"""Independent certificate for the part-2 answer.

Rebuilds the full linear system from scratch (single coefficient row, two
right-hand sides for the two axes), Gauss-Jordans it exactly over Fractions,
assigns every free parameter 0, then verifies all raw instructions in the
input.  Reports X and whether X's pivot row is free of free parameters
(i.e. whether X is uniquely determined).
"""

from fractions import Fraction

import solve


def main() -> int:
    try:
        with open("input.txt") as f:
            text = f.read()
    except OSError as exc:
        raise SystemExit(f"cannot read input.txt: {exc}") from None

    cons = solve.parse(text)
    known, rest, conflicts = solve.propagate(cons)
    if conflicts:
        raise SystemExit(f"{len(conflicts)} contradictions during propagation")

    unknowns = sorted({n for c in rest for n in solve.variables(c)} - known.keys())
    idx = {n: i for i, n in enumerate(unknowns)}
    m = len(unknowns)

    rows: list[list[Fraction]] = []  # [coefficients..., rhs_x, rhs_y]
    for c in rest:
        coefs = [Fraction(0)] * m
        rhs = [Fraction(0), Fraction(0)]
        for axis in (0, 1):
            terms, rhs_c = solve.equation(c, axis)
            rhs[axis] += rhs_c
            for n, coef in terms:
                if n in idx:
                    if axis == 0:  # coefficients are axis-independent; take one pass
                        coefs[idx[n]] += coef
                else:
                    rhs[axis] -= coef * known[n][axis]
        if any(coefs):
            rows.append(coefs + rhs)
        elif any(rhs):
            raise SystemExit("inconsistent constraint (folded constants disagree)")

    top = 0
    pivot_of: dict[int, int] = {}
    for col in range(m):
        p = next((r for r in range(top, len(rows)) if rows[r][col]), None)
        if p is None:
            continue
        rows[top], rows[p] = rows[p], rows[top]
        for r in range(len(rows)):
            if r != top and rows[r][col]:
                f = rows[r][col] / rows[top][col]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[top], strict=True)]
        pivot_of[col] = top
        top += 1
    for r in rows[top:]:
        if any(r[:m]) and any(r[m:]):
            raise SystemExit("inconsistent system")

    pos = dict(known)
    for col, row_idx in pivot_of.items():
        row = rows[row_idx]
        pos[unknowns[col]] = (row[m] / row[col], row[m + 1] / row[col])
    zero = (Fraction(0), Fraction(0))
    for n in unknowns:  # free parameters := 0
        pos.setdefault(n, zero)

    xi = idx["X"]
    forced = xi in pivot_of and not any(rows[pivot_of[xi]][j]
                                        for j in range(m) if j != xi)
    print(f"named {len(pos)} locations, {len(unknowns) - len(pivot_of)} free parameters")
    print(f"X uniquely determined: {forced}")
    if "X" in pos:
        print(f"X = {pos['X'][0]}, {pos['X'][1]}")

    bad = 0
    for c in cons:
        if isinstance(c, solve.At):
            ok = pos[c.name] == (Fraction(c.point[0]), Fraction(c.point[1]))
        elif isinstance(c, solve.Offset):
            p, src = pos[c.name], pos[c.src]
            ok = p[0] - src[0] == c.delta[0] and p[1] - src[1] == c.delta[1]
        else:
            p, left, right = pos[c.name], pos[c.left], pos[c.right]
            ok = 2 * p[0] == left[0] + right[0] and 2 * p[1] == left[1] + right[1]
        if not ok:
            bad += 1
            print("VIOLATION:", c)
    print(f"{len(cons) - bad}/{len(cons)} instructions satisfied"
          + ("" if not bad else f", {bad} VIOLATIONS"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
