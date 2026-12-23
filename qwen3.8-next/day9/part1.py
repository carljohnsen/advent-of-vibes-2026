"""Day 9 part 1: print time of the mainboard after deducing the obvious traces.

python3 part1.py [input.txt]
"""

from __future__ import annotations

import sys
from pathlib import Path

from mainboard import Mainboard


def solve(text: str) -> int:
    """Deduce as many damaged traces as possible, then cost the result."""
    board = Mainboard.parse(text)
    board.deduce()
    return board.print_time()


def main(argv: list[str]) -> None:
    """Print the part 1 answer for the board read from ``argv[1]``."""
    path = Path(argv[1]) if len(argv) > 1 else Path("input.txt")
    print(solve(path.read_text()))


if __name__ == "__main__":
    main(sys.argv)
