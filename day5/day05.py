"""Day 5: Rhythmic Factory -- reachability on a fancy microwave.

The screen starts at 0 and every button is a pure function ``int -> int``, so a
microwave is a set of transitions and both parts ask for the values reachable
from 0 by breadth-first search: three layers deep for part one, and out to a
fixpoint on a four digit screen for part two.

>>> part1(EXAMPLE)
4268
>>> part2(EXAMPLE)
35332647
"""

from __future__ import annotations

import re
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

Button = Callable[[int], int]

EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"

_SUBSTITUTE = re.compile(r"(\d)->(\d)")
_OPERAND = re.compile(r"([*/])(\d+)")


def read(digits: str) -> int:
    """Read a decimal digit string back off the screen.

    >>> read("0173")
    173
    """
    try:
        return int(digits)
    except ValueError as malformed:  # every caller below builds digits from [0-9]
        raise ValueError(f"not a digit string: {digits!r}") from malformed


def append(text: str) -> Button:
    """``[A]``: append A, which replaces the screen when it shows 0."""
    return lambda screen: read(f"{screen}{text}")


def substitute(src: str, dst: str) -> Button:
    """``[A->B]``: rewrite every digit A on the screen as digit B."""
    return lambda screen: read(str(screen).replace(src, dst))


def octal(screen: int) -> int:
    """``[oct]``: show the octal representation as if it were decimal."""
    return read(format(screen, "o"))


def backspace(screen: int) -> int:
    """``[bksp]``: drop the rightmost digit, leaving 0 for a one digit screen."""
    return screen // 10


def scale(factor: int) -> Button:
    """``[*A]``: multiply."""
    return lambda screen: screen * factor


def divide(divisor: int) -> Button:
    """``[/A]``: divide, rounded down."""
    return lambda screen: screen // divisor


def parse(buttons: str) -> tuple[Button, ...]:
    """Compile the whitespace separated button labels of a puzzle input.

    >>> pressed = parse(EXAMPLE)
    >>> [button(123) for button in pressed]
    [1239, 1107, 61, 923, 173, 12]
    >>> parse("[nope]")
    Traceback (most recent call last):
        ...
    ValueError: unknown button: '[nope]'
    """
    parsed: list[Button] = []
    for label in buttons.split():
        body = label.strip("[]")
        if body == "oct":
            button: Button = octal
        elif body == "bksp":
            button = backspace
        elif (digits := _SUBSTITUTE.fullmatch(body)) is not None:
            button = substitute(*digits.groups())
        elif (operand := _OPERAND.fullmatch(body)) is not None:
            amount = read(operand[2])
            button = scale(amount) if operand[1] == "*" else divide(amount)
        elif body.isdigit():
            button = append(body)
        else:
            raise ValueError(f"unknown button: {label!r}")
        parsed.append(button)
    return tuple(parsed)


def reachable(
    buttons: Iterable[Button], presses: int | None = None, digits: int | None = None
) -> set[int]:
    """Every value reachable from 0, one breadth-first layer per button press.

    ``presses`` caps the number of presses (``None`` runs to a fixpoint), and
    ``digits`` caps the screen width: a button that would need more digits than
    the screen has does nothing instead.

    >>> len(reachable(parse(EXAMPLE), presses=3))
    22
    >>> sorted(reachable([backspace], presses=3))
    [0]
    >>> sorted(reachable([append("1")], presses=3, digits=2))
    [0, 1, 11]
    """
    limit = 10**digits if digits is not None else None

    def press(button: Button, screen: int) -> int:
        result = button(screen)
        return screen if limit is not None and result >= limit else result

    seen = {0}
    frontier = seen
    depth = 0
    while frontier and (presses is None or depth < presses):
        frontier = {press(b, screen) for screen in frontier for b in buttons} - seen
        seen |= frontier
        depth += 1
    return seen


def part1(buttons: str) -> int:
    """Sum every value reachable in at most three button presses."""
    return sum(reachable(parse(buttons), presses=3))


def part2(buttons: str) -> int:
    """Sum every value reachable with any number of presses on a four digit screen."""
    return sum(reachable(parse(buttons), digits=4))


def main(argv: list[str]) -> int:
    """Solve the input ``argv[0]`` (default ``input.txt``), parts ``argv[1:]``.

    >>> main(["sample_input.txt", "1", "2"])
    4268
    35332647
    0
    """
    path = Path(argv[0]) if argv else Path("input.txt")
    parts = {"1": part1, "2": part2}
    for name in argv[1:] or parts:
        print(parts[name](path.read_text()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
