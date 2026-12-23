#!/usr/bin/env python3
"""Part 1: total instructions needed to reprint every barcode in the list.

Usage: part1.py [INPUT] [OUTPUT]   (defaults: input.txt -> output1.txt)
"""

from __future__ import annotations

import sys
from pathlib import Path

from pier import instruction_length


def barcode_total(document: str) -> int:
    """Sum the fewest instructions for each barcode line of the document."""
    return sum(
        instruction_length(line) for line in document.split() if line
    )


def main(argv: list[str]) -> int:
    source = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    target = Path(argv[2]) if len(argv) > 2 else Path("output1.txt")
    answer = barcode_total(source.read_text())
    target.write_text(f"{answer}\n")
    print(f"{source}: {answer} instruction(s) -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
