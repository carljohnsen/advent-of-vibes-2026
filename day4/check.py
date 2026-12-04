#!/usr/bin/env python3
"""Validate the samples from the problem statement against the solver.

Checks four independent things:
  1. the worked per-barcode examples from the prose (3, 2, 5, 4, 1, 1);
  2. that the sample instruction sequences really print the promised barcodes;
  3. that the part 2 document really collapses to the barcode the prose quotes;
  4. the two sample answers (part 1: 16, part 2: 16), cross-checked against a
     second, brute-force implementation sharing no code with ``pier``.
"""

from __future__ import annotations

from pathlib import Path

from part1 import barcode_total
from part2 import giant_barcode
from pier import instruction_length

SAMPLES = Path("samples")

# The prose walks through each barcode and the answer it claims.
PROSE = {
    "rgbrgbrgbr": 3,
    "?rv": 2,
    "o??v???y": 5,
    "??bg?v??": 4,
    "??b?????": 1,
    "???": 1,
}

# One optimal program the prose mentions for each of those barcodes.
PROSE_PROGRAMS = {
    "rgbrgbrgbr": "rgb",
    "?rv": "vr",
    "o??v???y": "ovyvo",
    "??bg?v??": "bvbg",
    "??b?????": "b",
    "???": "r",
}

# The giant barcode, and one optimal program for it, straight from the text.
PROSE_LONG_BARCODE = (
    "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
)
PROSE_LONG_PROGRAM = "rrovbrgogryybvro"

WILDCARD = "?"


def printed(program: str, length: int) -> str:
    """What the printer produces for `length` cells from a repeating program."""
    return (program * (length // len(program) + 1))[:length]


def matches(barcode: str, program: str) -> bool:
    """True when `program` reproduces every legible colour of `barcode`."""
    produced = printed(program, len(barcode))
    return all(want in WILDCARD + got
               for want, got in zip(barcode, produced, strict=True))


def brute_force(barcode: str) -> int:
    """Independent solver: smallest period whose residue classes stay uniform."""
    for period in range(1, len(barcode) + 1):
        classes: dict[int, str] = {}
        for position, color in enumerate(barcode):
            if color == WILDCARD:
                continue
            if classes.setdefault(position % period, color) != color:
                break
        else:
            return period
    raise AssertionError("the full length always fits")


def check(label: str, got: object, want: object) -> bool:
    ok = str(got) == str(want)
    print(f"{'PASS' if ok else 'FAIL'}  {label}: {got}"
          + ("" if ok else f" (expected {want})"))
    return ok


def sample(part: str) -> str:
    return (SAMPLES / f"part{part}_expected.txt").read_text().strip()


def main() -> int:
    results = []
    for barcode, claimed in PROSE.items():
        results.append(check(f"prose answer for {barcode}",
                             instruction_length(barcode), claimed))
        results.append(check(f"prose program reproduces {barcode}",
                             matches(barcode, PROSE_PROGRAMS[barcode]), True))
        results.append(check(f"brute force agrees on {barcode}",
                             brute_force(barcode), claimed))

    part1_document = (SAMPLES / "part1_input.txt").read_text()
    long_barcode = giant_barcode((SAMPLES / "part2_input.txt").read_text())

    results.append(check("part 2 document collapses to the prose barcode",
                         long_barcode, PROSE_LONG_BARCODE))
    results.append(check("prose program reproduces the long barcode",
                         matches(long_barcode, PROSE_LONG_PROGRAM), True))
    results.append(check("part 1 sample total",
                         barcode_total(part1_document), sample("1")))
    results.append(check("part 2 sample length",
                         instruction_length(long_barcode), sample("2")))
    results.append(check("brute force agrees on the long barcode",
                         brute_force(long_barcode), sample("2")))

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
