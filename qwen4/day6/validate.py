#!/usr/bin/env python3
"""Validate both parts of Day 6 against the samples in the problem texts.

Part 1 sample (from part1.txt): the 3x3 grid whose middle light is ``6``.
Part 2 sample (from part2.txt): the same grid, but with lights 1, 2, 3 placed
at (11,20), (10,22), (12,20); light 7 must then land at (12,22).

Run:
    python3 validate.py
"""

from __future__ import annotations

import subprocess
import sys

from airfield import (
    centre_light,
    grid_coordinates,
    orient_and_locate,
    parse_manual,
)

SAMPLE_PATH = "sample_input.txt"
SAMPLE1_EXPECTED = "6"
# Part 2 sample anchors / target / expected position, straight from part2.txt.
SAMPLE_ANCHORS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
SAMPLE_TARGET = 7
SAMPLE2_EXPECTED = (12, 22)


def _expect(condition: bool, message: str) -> None:
    """Fail loudly if a validation check does not hold."""
    if not condition:
        raise AssertionError(message)


def _check_grid_invariants(adjacency: dict[int, set[int]]) -> None:
    """Reconstructed coordinates must be a contiguous, adjacency-consistent grid."""
    coordinates, side = grid_coordinates(adjacency)
    seen = set(coordinates.values())
    expected = {(r, c) for r in range(side) for c in range(side)}
    _expect(seen == expected, "coordinates are not a contiguous side x side block")
    for light, wires in adjacency.items():
        for other in wires:
            dr = abs(coordinates[light][0] - coordinates[other][0])
            dc = abs(coordinates[light][1] - coordinates[other][1])
            _expect(
                dr + dc == 1,
                f"wired lights {light}-{other} are not orthogonal neighbours",
            )


def main() -> int:
    try:
        with open(SAMPLE_PATH, encoding="utf-8") as handle:
            adjacency = parse_manual(handle)
    except OSError as exc:
        print(f"error: cannot read {SAMPLE_PATH!r}: {exc}", file=sys.stderr)
        return 1

    _check_grid_invariants(adjacency)

    # Part 1 via the library function.
    centre = centre_light(adjacency)
    _expect(str(centre) == SAMPLE1_EXPECTED, f"part1 centre {centre} != {SAMPLE1_EXPECTED}")

    # Part 1 via the CLI script, to exercise the real entry point.
    result = subprocess.run(
        [sys.executable, "part1.py", SAMPLE_PATH, "sample_out1.txt"],
        capture_output=True,
        text=True,
        check=True,
    )
    _expect(
        result.stdout.strip() == SAMPLE1_EXPECTED,
        f"part1.py stdout {result.stdout.strip()!r} != {SAMPLE1_EXPECTED!r}",
    )

    # Part 2 via the library function.
    located = orient_and_locate(adjacency, SAMPLE_ANCHORS, SAMPLE_TARGET)
    _expect(located == SAMPLE2_EXPECTED, f"part2 {located} != {SAMPLE2_EXPECTED}")

    print("part1 OK: centre =", centre)
    print(f"part2 OK: light {SAMPLE_TARGET} -> {located[0]},{located[1]}")
    print("ALL SAMPLE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
