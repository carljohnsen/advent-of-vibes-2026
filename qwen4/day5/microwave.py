"""The fancy microwave: parse button labels into value-transforming callables.

A screen value is an integer; what the screen displays is ``str(value)``.
Each parsed button is a callable ``value -> new value``:

* ``[A]``    appends digit A (a displayed 0 is replaced by A instead)
* ``[*A]``   multiplies the value by A
* ``[/A]``   divides the value by A, rounded down
* ``[A->B]`` replaces every digit A in the value with digit B
* ``[oct]``  replaces the value with the digits of its octal representation
* ``[bksp]`` removes the rightmost digit (a single digit becomes 0)
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable

Button = Callable[[int], int]

_LABEL = re.compile(r"\[([^\]]*)\]")
_REPLACE = re.compile(r"(\d+)->(\d+)")
_MULTIPLY = re.compile(r"\*(\d+)")
_DIVIDE = re.compile(r"/(\d+)")
_DIGIT = re.compile(r"\d+")


def _digits(text: str) -> int:
    """Parse a digit-only string back to a number.

    Every caller passes a regex-validated label, the digit-only output of
    ``str.replace`` between digits, or the digit-only tail of ``oct()`` —
    so ``int()`` cannot raise here.
    """
    return int(text)  # pi-lens-ignore: unchecked-numeric-parse-python


def _append(a: int) -> Button:
    return lambda v: a if v == 0 else v * 10 + a


def _multiply(a: int) -> Button:
    return lambda v: v * a


def _divide(a: int) -> Button:
    return lambda v: v // a


def _replace(a: str, b: str) -> Button:
    return lambda v: _digits(str(v).replace(a, b))


def _octal(v: int) -> int:
    return _digits(oct(v)[2:])


def _backspace(v: int) -> int:
    return v // 10


def parse(line: str) -> list[Button]:
    """Turn a line of button labels into one callable per button."""
    buttons: list[Button] = []
    for label in _LABEL.findall(line):
        if label == "oct":
            buttons.append(_octal)
        elif label == "bksp":
            buttons.append(_backspace)
        elif (match := _REPLACE.fullmatch(label)) is not None:
            buttons.append(_replace(match.group(1), match.group(2)))
        elif (match := _MULTIPLY.fullmatch(label)) is not None:
            buttons.append(_multiply(_digits(match.group(1))))
        elif (match := _DIVIDE.fullmatch(label)) is not None:
            buttons.append(_divide(_digits(match.group(1))))
        elif _DIGIT.fullmatch(label) is not None:
            buttons.append(_append(_digits(label)))
        else:
            raise ValueError(f"unknown button label: {label!r}")
    return buttons


def spread(buttons: Iterable[Button], presses: int) -> set[int]:
    """Every value reachable from 0 with at most ``presses`` button presses."""
    seen = {0}
    for _ in range(presses):
        # The comprehension finishes before the set is updated, so this is
        # safe: after round k, `seen` holds everything reachable in <= k presses.
        seen |= {button(value) for value in seen for button in buttons}
    return seen
