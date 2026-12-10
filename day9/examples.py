"""Sample mainboards from the puzzle text, with their known print times."""

from __future__ import annotations

from mainboard import Mainboard

TINY = Mainboard.parse(
    """
    F-7
    |#|
    L-J
    """
)

CORNER = Mainboard.parse(
    """
    ...#..
    ......
    F...F.
    L..7..
    ......
    ...#..
    """
)

SCRATCH = Mainboard.parse(
    """
    ..........
    .|.F..|...
    ..|....-..
    ...L.F-..J
    L...#...-.
    .....-...|
    ..7#L..|..
    |.........
    ..||..-.-.
    ..........
    """
)

#: Part 1: print time after deducing every trace with only one possible shape.
PART1_EXAMPLES: list[tuple[str, Mainboard, int]] = [
    ("tiny", TINY, 50_104),
    ("corner", CORNER, 290_521),
    ("scratch", SCRATCH, 1_853_455),
]

#: Part 2: print time of a fully repaired board whose traces form one loop.
PART2_EXAMPLES: list[tuple[str, Mainboard, int]] = [
    ("corner", CORNER, 662_985),
    ("scratch", SCRATCH, 2_663_193),
]

#: The fully repaired board the puzzle text prints for the SCRATCH sample.
SCRATCH_SOLUTION = Mainboard.parse(
    """
    F7F-7F7F-7
    |||FJ||L7|
    ||||FJL-J|
    |LJLJF---J
    L--7#L---7
    F--JF-7F7|
    |F7#L7||||
    |||F7|LJLJ
    |||||L---7
    LJLJL----J
    """
)
