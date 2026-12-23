#!/usr/bin/env python3
"""Part 2: the whole document is one barcode -- drop the newlines, solve once.

Usage: part2.py [INPUT] [OUTPUT]   (defaults: input.txt -> output2.txt)
"""

from __future__ import annotations

import sys
from pathlib import Path

from pier import instruction_length


def giant_barcode(document: str) -> str:
    """The document with all whitespace removed: one very long barcode."""
    return "".join(document.split())


def main(argv: list[str]) -> int:
    source = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    target = Path(argv[2]) if len(argv) > 2 else Path("output2.txt")
    barcode = giant_barcode(source.read_text())
    answer = instruction_length(barcode)
    target.write_text(f"{answer}\n")
    print(f"{source}: barcode of {len(barcode)} colours needs "
          f"{answer} instruction(s) -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
