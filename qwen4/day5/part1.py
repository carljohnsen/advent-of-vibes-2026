#!/usr/bin/env python3
"""Day 5, part 1 — Rhythmic Factory.

Sum every distinct number reachable from 0 with at most three button presses.
Part 1 has no screen-size limit, so presses always take effect.
"""

from __future__ import annotations

import sys
from pathlib import Path

from microwave import parse, spread

PRESSES = 3


def reachable(buttons: list, presses: int = PRESSES) -> set[int]:
    """Every value reachable from 0 with at most ``presses`` presses."""
    return spread(buttons, presses)


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path(__file__).with_name("input.txt")
    buttons = parse(path.read_text())
    print(sum(reachable(buttons)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
