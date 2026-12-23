"""Day 4: Perilous Pier -- fewest printer instructions for a damaged barcode.

The printer replays its instruction list over and over and truncates to the
wanted length, so ``k`` instructions print a barcode with period ``k``: every
position ``i`` must show the same colour as position ``i + k``.

Consequently two legible colours that sit a distance ``d`` apart and disagree
rule out every ``k`` that divides ``d``.  Call such a distance *bad*.  A program
length ``k`` works exactly when none of ``k, 2k, 3k, ... < len(barcode)`` is bad,
and the answer is the smallest working ``k`` (``len(barcode)`` always works,
because it has no multiple below the length).

Badness is measured with the whole barcode packed into Python integers used as
bitsets: bit ``i`` of ``MASKS[c]`` marks a legible ``c`` at position ``i``, so
``MASKS[c] & (MASKS[c] >> d)`` is non-zero exactly when some pair of positions
``d`` apart both read ``c``.  One shift per colour decides a whole distance.
"""

from __future__ import annotations

from functools import cache

WILDCARD = "?"


def _bitmasks(barcode: str) -> tuple[int, tuple[int, ...]]:
    """Pack the barcode into bitsets; bit ``i`` describes position ``i``.

    Returns the mask of legible positions plus one mask per colour present.
    """
    flipped = barcode[::-1]  # leftmost character of the literal is the top bit
    legible = int("".join("0" if ch == WILDCARD else "1" for ch in flipped), 2)
    colors = tuple(
        int("".join("1" if ch == color else "0" for ch in flipped), 2)
        for color in sorted(set(barcode) - {WILDCARD})
    )
    return legible, colors


@cache
def _is_bad(legible: int, masks: tuple[int, ...], distance: int) -> bool:
    """True when some pair of legible positions ``distance`` apart disagrees."""
    pair = legible & (legible >> distance)
    if not pair:
        return False
    agree = 0
    for mask in masks:
        agree |= mask & (mask >> distance)
    return bool(pair & ~agree)


def instruction_length(barcode: str) -> int:
    """Fewest instructions that make the printer match every legible colour."""
    length = len(barcode)
    if length == 0:
        return 0
    legible, masks = _bitmasks(barcode)

    def works(k: int) -> bool:
        return not any(_is_bad(legible, masks, d) for d in range(k, length, k))

    return next(k for k in range(1, length + 1) if works(k))
