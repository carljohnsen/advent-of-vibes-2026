#!/usr/bin/env python3
"""Day 5, part 2 — Rhythmic Factory.

Sum every distinct number reachable from 0 with any number of button presses.
The screen shows at most four digits, so a press that would produce a
five-digit value has no effect; every reachable value is therefore in
0..9999 and a plain reachability search closes in finite time.
"""

from __future__ import annotations

import sys
from pathlib import Path

from microwave import Button, parse

LIMIT = 10_000  # one past the largest four-digit value


def reachable(buttons: list[Button]) -> set[int]:
    """Every value reachable from 0 with any number of presses."""
    seen = {0}
    frontier = [0]
    while frontier:
        value = frontier.pop()
        for button in buttons:
            nxt = button(value)
            # A press whose result exceeds four digits does nothing; since
            # every button preserves digit count except [A], [*A] and [oct],
            # "result < LIMIT" exactly captures "fits on the screen".
            if nxt < LIMIT and nxt not in seen:
                seen.add(nxt)
                frontier.append(nxt)
    return seen


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else Path(__file__).with_name("input.txt")
    buttons = parse(path.read_text())
    print(sum(reachable(buttons)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
