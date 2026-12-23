"""Samples from the puzzle text, run through ``day06`` as a test suite.

python3 -m unittest test_day06 -v      # or: python3 test_day06.py
"""

from __future__ import annotations

import unittest
from pathlib import Path

import day06

HERE = Path(__file__).parent
SAMPLE_ANCHORS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}

# The example grid from the puzzle text, laid out the way it drew it::
#     4--9--2
#     |  |  |
#     1--6--5
#     |  |  |
#     3--8--7
EXAMPLE_LAYOUT = [
    {4: (0, 0), 9: (0, 1), 2: (0, 2)},
    {1: (1, 0), 6: (1, 1), 5: (1, 2)},
    {3: (2, 0), 8: (2, 1), 7: (2, 2)},
]


def manual() -> str:
    """The 9-light instruction manual from the puzzle text."""
    return (HERE / "sample_input.txt").read_text(encoding="utf-8")


class Unfold(unittest.TestCase):
    """Part 1: reconstructing the grid from the wires."""

    def setUp(self) -> None:
        self.wires = day06.parse_manual(manual())

    def test_manual_is_read_both_ways(self) -> None:
        """``7-8`` means the same as ``8-7``."""
        self.assertEqual(self.wires[7], {5, 8})
        self.assertEqual(self.wires[8], {3, 6, 7})
        self.assertEqual(self.wires[6], {9, 8, 1, 5})

    def test_embedding_is_the_drawing_up_to_symmetry(self) -> None:
        """Some flip/rotation of the embedding is exactly the grid as drawn."""
        grid = day06.embed(self.wires)
        drawn = {light: cell for row in EXAMPLE_LAYOUT for light, cell in row.items()}
        for a, cell_a in grid.items():
            for b, cell_b in grid.items():
                unfolded = manhattan(cell_a, cell_b)
                self.assertEqual(
                    unfolded,
                    manhattan(drawn[a], drawn[b]),
                    f"lights {a}-{b} break the example's shape",
                )

    def test_middle_light(self) -> None:
        """The light in the middle of the grid is 6."""
        self.assertEqual(day06.middle_light(self.wires), 6)

    def test_part1_answer(self) -> None:
        """End to end against the recorded expected output."""
        self.assertEqual(day06.solve("part1", manual()), expected("1"))


class Orient(unittest.TestCase):
    """Part 2: putting the grid in the correct orientation."""

    def test_example_coordinates(self) -> None:
        """Lights 1, 2, 3 at 11,20 / 10,22 / 12,20 put light 7 at 12,22."""
        answer = day06.solve("part2", manual(), SAMPLE_ANCHORS, query=7)
        self.assertEqual(answer, expected("2"))

    def test_orientation_recovers_every_anchor(self) -> None:
        """The chosen isometry is the one that explains all three anchors."""
        grid = day06.embed(day06.parse_manual(manual()))
        for light, spot in SAMPLE_ANCHORS.items():
            self.assertEqual(day06.place(grid, SAMPLE_ANCHORS, light), spot)

    def test_both_orientations_are_considered(self) -> None:
        """A mirrored set of anchors needs the reflection branch."""
        grid = day06.embed(day06.parse_manual(manual()))
        mirrored = {light: (x, -y) for light, (x, y) in SAMPLE_ANCHORS.items()}
        x, y = day06.place(grid, mirrored, 7)
        self.assertEqual((x, y), (12, -22))

    def test_part2_answer(self) -> None:
        """End to end against the recorded expected output."""
        self.assertEqual(
            day06.solve("part2", manual(), SAMPLE_ANCHORS, query=7), expected("2")
        )


class RealInput(unittest.TestCase):
    """The actual manual is a square grid, which is a precondition of the method."""

    def manual_text(self) -> str:
        path = HERE / "input.txt"
        if not path.exists():
            self.skipTest("puzzle input not present")
        return path.read_text(encoding="utf-8")

    def test_input_embeds_as_a_square(self) -> None:
        """``embed`` self-checks the tiling; it must not raise."""
        wires = day06.parse_manual(self.manual_text())
        grid = day06.embed(wires)
        side = 1 + max(max(cell) for cell in grid.values())
        self.assertEqual(len(grid), side * side)

    def test_anchors_are_reachable(self) -> None:
        """Lights 1, 2, 3 and 2026 all exist in the manual."""
        wires = day06.parse_manual(self.manual_text())
        self.assertTrue({1, 2, 3, day06.QUERY} <= set(wires))


def manhattan(left: tuple[int, int], right: tuple[int, int]) -> int:
    """Wire-length between two lattice cells: how far apart they really are."""
    return abs(left[0] - right[0]) + abs(left[1] - right[1])


def expected(part: str, sample: str = "sample") -> str:
    """Expected output recorded for the sample of the given part."""
    return (HERE / f"{sample}_output{part}.txt").read_text(encoding="utf-8").strip()


def suite() -> unittest.TestSuite:
    """Everything, so ``python3 test_day06.py`` works too."""
    loader = unittest.TestLoader()
    return unittest.TestSuite(
        [loader.loadTestsFromTestCase(cls) for cls in (Unfold, Orient, RealInput)]
    )


if __name__ == "__main__":
    raise SystemExit(
        not unittest.TextTestRunner(verbosity=2).run(suite()).wasSuccessful()
    )
