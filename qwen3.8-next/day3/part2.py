#!/usr/bin/env python3
"""Day 3 part 2: how many squares of any rotation does the map contain?"""

import pathlib
import sys

from squares import count_any, trees_from


def main(argv: list[str]) -> int:
    """Solve argv[1], print the answer, file it in argv[2]; returns 0 on success."""
    source = pathlib.Path(argv[1] if len(argv) > 1 else "input.txt")
    answer = count_any(trees_from(source.read_text()))
    pathlib.Path(argv[2] if len(argv) > 2 else "output2.txt").write_text(f"{answer}\n")
    print(answer)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
