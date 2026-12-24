#!/usr/bin/env python3
"""Validate solve1.py / solve2.py against the samples from the problem texts.

Each sample file in samples/ is fed to the corresponding solver as a
subprocess; stdout must equal the expected total printed in part1.txt /
part2.txt. Additionally, the part 2 greedy trick is checked against an
exhaustive search over all rearrangements for many small random programs.
"""

import random
import subprocess
import sys
from itertools import permutations

from solve1 import total_distance
from solve2 import best_distance

# (sample file, expected distance) taken from the problem texts.
PART1_SAMPLES = [
    ("samples/p1_obbvb.txt", 16),
    ("samples/p1_roygbv.txt", 11),
    ("samples/p1_vbgyor.txt", 30),
    ("samples/p1_vvvvvv.txt", 35),
]
PART2_SAMPLES = [
    ("samples/p2_rybryb.txt", 32),
    ("samples/p2_vrvbvg.txt", 33),
    ("samples/p2_groovyyoyo.txt", 55),
    ("samples/p2_roygbvroygbvroygbv.txt", 103),
]


def parse_total(text: str) -> int:
    """Parse a solver's printed distance, failing loudly on junk output."""
    try:
        return int(text)
    except ValueError as error:
        raise SystemExit(f"unexpected solver output: {text!r}") from error


def check_samples() -> int:
    failures = 0
    for path, expected in PART1_SAMPLES:
        result = subprocess.run(
            [sys.executable, "solve1.py", path],
            capture_output=True,
            text=True,
            check=True,
            timeout=300,
        )
        got = parse_total(result.stdout)
        status = "ok" if got == expected else "FAIL"
        failures += got != expected
        print(f"[{status}] solve1 {path}: got {got}, expected {expected}")
    for path, expected in PART2_SAMPLES:
        result = subprocess.run(
            [sys.executable, "solve2.py", path],
            capture_output=True,
            text=True,
            check=True,
            timeout=300,
        )
        got = parse_total(result.stdout)
        status = "ok" if got == expected else "FAIL"
        failures += got != expected
        print(f"[{status}] solve2 {path}: got {got}, expected {expected}")
    return failures


def brute_force_best(program: str) -> int:
    """Maximum total distance over every distinct rearrangement of *program*."""
    return max(
        total_distance("".join(order)) for order in set(permutations(sorted(program)))
    )


def check_greedy_optimality(trials: int = 300, max_len: int = 8) -> int:
    rng = random.Random(20251224)
    failures = 0
    for _ in range(trials):
        program = "".join(rng.choice("roygbv") for _ in range(rng.randint(1, max_len)))
        if best_distance(program) != brute_force_best(program):
            failures += 1
            print(f"[FAIL] greedy suboptimal for {program}")
    print(
        f"[{'ok' if not failures else 'FAIL'}] greedy == brute force on "
        f"{trials} random programs (length <= {max_len})"
    )
    return failures


def main() -> None:
    failures = check_samples() + check_greedy_optimality()
    if failures:
        raise SystemExit(f"{failures} check(s) failed")
    print("all checks passed")


if __name__ == "__main__":
    main()
