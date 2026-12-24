#!/usr/bin/env python3
"""Advent of Code 2026 - Day 8, Part 1: Word Pass.

Grow the seed with the string-extension algorithm until the string is
long enough to contain the password, then read the password off.

Step n copies the n letters starting at the nth letter of the current
string (1-based), in reverse order, onto the end of the string.
"""

import sys


def parse(path):
    """Read the Elves' parameters: seed, password start, password length."""
    params = {}
    try:
        with open(path) as f:
            for line in f:
                if ":" in line:
                    key, _, value = line.partition(":")
                    params[key.strip()] = value.strip()
    except OSError as exc:
        raise SystemExit(f"cannot read {path}: {exc}") from exc
    try:
        return (
            params["Seed"],
            int(params["Password start"]),
            int(params["Password length"]),
        )
    except (KeyError, ValueError) as exc:
        raise SystemExit(f"malformed input in {path}: {exc}") from exc


def extend_until(seed, needed):
    """Extend seed until it holds at least `needed` letters."""
    letters = list(seed)
    n = 1
    while len(letters) < needed:
        # letters n..2n (1-based) -> slice [n-1 : 2n-1], reversed
        if len(letters) < 2 * n - 1:
            raise ValueError("source block does not fit")
        letters.extend(reversed(letters[n - 1 : 2 * n - 1]))
        n += 1
    return "".join(letters)


def main(argv):
    path = argv[1] if len(argv) > 1 else "input.txt"
    seed, start, length = parse(path)
    word = extend_until(seed, start + length - 1)[start - 1 : start + length - 1]
    print(word)


if __name__ == "__main__":
    main(sys.argv)
