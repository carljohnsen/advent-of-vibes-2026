"""Validate both counters against the worked examples and a brute-force oracle.

Run with ``python3 -m unittest -v`` (or ``python3 test_squares.py``).
"""

import pathlib
import random
import unittest

from squares import Map, count_aligned, count_any, trees_from

SAMPLES = pathlib.Path(__file__).parent / "samples"


def brute_force_squares(trees: Map) -> set[frozenset[tuple[int, int]]]:
    """Every square, found the slow way: walk each tree along each side vector.

    Deliberately unlike either solution -- it enumerates side vectors rather
    than diagonals or row pairs, and de-duplicates squares explicitly instead
    of dividing out a known multiplicity.
    """
    if not trees:
        return set()
    reach = max(max(abs(r) for r, _ in trees), max(abs(c) for _, c in trees)) + 1
    squares: set[frozenset[tuple[int, int]]] = set()
    for row, col in trees:
        for rise in range(-reach, reach + 1):
            for run in range(-reach, reach + 1):
                if (rise, run) == (0, 0):
                    continue
                corners = frozenset(
                    {
                        (row, col),
                        (row + rise, col + run),
                        (row + rise - run, col + run + rise),
                        (row - run, col + rise),
                    }
                )
                if len(corners) == 4 and corners <= trees:
                    squares.add(corners)
    return squares


def is_aligned(square: frozenset[tuple[int, int]]) -> bool:
    """True when a square's corners share two rows and two columns."""
    rows = {row for row, _ in square}
    return len(rows) == 2 and len({col for _, col in square}) == 2


def random_map(rng: random.Random, size: int, density: float) -> Map:
    """A random ``size`` x ``size`` map, each cell a tree with ``density`` odds."""
    return frozenset(
        (row, col)
        for row in range(size)
        for col in range(size)
        if rng.random() < density
    )


class TestProblemSamples(unittest.TestCase):
    """The example maps quoted in the puzzle text, with their stated answers."""

    def check_part(self, part: int, counter) -> None:
        directory = SAMPLES / f"part{part}"
        names = sorted(grid.with_suffix("").name for grid in directory.glob("*.grid"))
        self.assertGreater(len(names), 3, f"no samples discovered for part {part}")
        for name in names:
            with self.subTest(part=part, sample=name):
                text = (directory / f"{name}.grid").read_text()
                wanted = int((directory / f"{name}.answer").read_text())
                self.assertEqual(counter(trees_from(text)), wanted)

    def test_part1_samples(self) -> None:
        self.check_part(1, count_aligned)

    def test_part2_samples(self) -> None:
        self.check_part(2, count_any)


class TestAgainstOracle(unittest.TestCase):
    """Random maps compared with the independent brute-force enumeration."""

    def test_counts_match_oracle(self) -> None:
        rng = random.Random(20261203)
        for trial in range(40):
            size = rng.choice((4, 5, 6, 7, 8))
            trees = random_map(rng, size, rng.choice((0.2, 0.35, 0.55, 0.8)))
            with self.subTest(trial=trial, size=size, trees=len(trees)):
                squares = brute_force_squares(trees)
                self.assertEqual(count_any(trees), len(squares))
                self.assertEqual(count_aligned(trees), sum(map(is_aligned, squares)))

    def test_empty_and_sparse_maps(self) -> None:
        for text in ("", "...\n...\n...", "#\n.\n.", ".#..\n....\n...."):
            with self.subTest(map=repr(text)):
                self.assertEqual(count_aligned(trees_from(text)), 0)
                self.assertEqual(count_any(trees_from(text)), 0)


if __name__ == "__main__":
    unittest.main()
