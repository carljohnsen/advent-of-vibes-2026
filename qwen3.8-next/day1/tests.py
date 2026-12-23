#!/usr/bin/env python3
"""Validate part1.py / part2.py against the samples from the problem texts.

Runs each solution as a subprocess over sample.txt and diffs stdout against
the matching sample<N>.expected.txt file.  Exits non-zero on any mismatch.
"""

import sys
from pathlib import Path
from subprocess import run

HERE = Path(__file__).parent
CASES = [(part, f"{HERE}/sample{n}.expected.txt") for part, n in (("part1", 1), ("part2", 2))]


def check(part: str, expected_file: str) -> bool:
    """Run `part` on sample.txt and report whether stdout matches the expectation."""
    result = run([sys.executable, f"{HERE}/{part}.py", f"{HERE}/sample.txt"],
                 capture_output=True, text=True, check=False)
    expected = Path(expected_file).read_text(encoding="utf-8").strip()
    got = result.stdout.strip()
    ok = result.returncode == 0 and got == expected
    print(f"{'PASS' if ok else 'FAIL'}  {part}: expected {expected}, got {got!r}"
          + ("" if ok else f" (exit {result.returncode}) {result.stderr.strip()}"))
    return ok


if __name__ == "__main__":
    if sys.argv[1:]:
        sys.exit("the samples are fixed: run ./tests.py with no arguments")
    sys.exit(0 if all(check(part, expected) for part, expected in CASES) else 1)
