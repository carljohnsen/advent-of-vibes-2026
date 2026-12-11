#!/usr/bin/env python3
"""Day 11: Sprawling Warehouse -- part 1.

Feed the item number to the warehouse logistics software and read the location
ID it reports: start the accumulator at ``ITEM`` and execute every instruction.
"""

from pathlib import Path
from sys import argv

from warehouse import ITEM, load_program, run

HERE = Path(__file__).with_name("input.txt")


def location(path: Path) -> int:
    """Where the software in ``path`` says the hard copy of pi is stored."""
    return run(load_program(path), ITEM)


def main() -> None:
    """Print where the software says the hard copy of pi is stored."""
    print(location(Path(argv[1]) if len(argv) > 1 else HERE))


if __name__ == "__main__":
    main()
