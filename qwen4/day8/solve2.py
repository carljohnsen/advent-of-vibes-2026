#!/usr/bin/env python3
"""Advent of Code 2026 - Day 8, Part 2: Word Pass (astronomical offset).

The password now starts ~10^14 letters into the extended string, which
can never be materialised.  Instead we trace each letter's position back
through the steps:

  * after n steps the string holds L(n) = len(seed) + n(n+1)/2 letters;
  * step n appends the reverse of letters n..2n-1, so a letter at
    position q with L(n-1) < q <= L(n) was appended by step n and came
    from position 2n + L(n-1) - q of the previous string;
  * letters at positions <= L(n-1) are untouched by step n, so we may
    skip straight to the next step that actually appended the position.

Each trace shrinks q to at most 2n while n falls to ~sqrt(2q), so a
letter this far out is found in a handful of arithmetic steps.
"""

import sys
from math import isqrt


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


def letter_at(seed, q):
    """The q-th letter (1-based) of the fully extended string."""
    base = len(seed)
    while q > base:
        # smallest n with base + n(n+1)/2 >= q: the step that appended q
        n = (isqrt(8 * (q - base) + 1) - 1) // 2
        if n * (n + 1) // 2 < q - base:
            n += 1
        # q lies in the block step n appended: L(n-1) < q <= L(n), and
        # that block is letters n..2n-1 reversed, so undo the append
        q = 2 * n + base + (n - 1) * n // 2 - q
    return seed[q - 1]


def main(argv):
    path = argv[1] if len(argv) > 1 else "input.txt"
    seed, start, length = parse(path)
    start += 10**14
    print("".join(letter_at(seed, start + i) for i in range(length)))


if __name__ == "__main__":
    main(sys.argv)
