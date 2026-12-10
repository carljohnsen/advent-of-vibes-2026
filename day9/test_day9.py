"""The worked examples of both problem texts, as validation for the solvers.

Run them directly to see the sample boards and their repairs:

    python3 test_day9.py

or check them quietly with pytest:

    pytest -q test_day9.py
"""

import sys

import examples
import part1
import part2


def test_part1_examples() -> None:
    """Deducing the obvious traces must reproduce the print times in the text."""
    for name, board, expected in examples.PART1_EXAMPLES:
        assert part1.solve(board.render()) == expected, name


def test_part2_examples() -> None:
    """The single-circuit repair must reproduce the print times in the text."""
    for name, board, expected in examples.PART2_EXAMPLES:
        assert part2.solve(board.render()) == expected, name


def test_scratch_repair() -> None:
    """The repaired scratch board is printed in the text; rebuild it exactly."""
    repaired = part2.Circuit(examples.SCRATCH.copy()).repair()
    assert repaired.tiles == [list(row) for row in examples.SCRATCH_SOLUTION.tiles]


def main() -> None:
    """Run every check, showing the boards; exit non-zero on any disagreement."""
    checks = (
        test_part1_examples,
        test_part2_examples,
        test_scratch_repair,
    )
    for name, board, _ in examples.PART1_EXAMPLES:
        repaired = board.copy()
        repaired.deduce()
        print(f"part 1 {name}, deduced:\n{repaired}")
    print(f"part 2 scratch, repaired:\n{examples.SCRATCH_SOLUTION}")
    failures = 0
    for check in checks:
        try:
            check()
        except AssertionError as error:
            failures += 1
            print(f"{check.__name__} FAILED: {error}")
        else:
            print(f"{check.__name__} OK")
    if failures:
        print(f"{failures} example(s) disagreed")
        sys.exit(1)
    print("all examples agree")


if __name__ == "__main__":
    main()
