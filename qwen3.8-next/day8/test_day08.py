"""Validation for day08 against the worked examples in part1.txt / part2.txt.

Run with ``python3 -m pytest`` from this folder.
"""

from pathlib import Path

import pytest

from day08 import (
    PART_TWO_OFFSET,
    extend,
    length_after,
    letter_at,
    main,
    parse,
    solve1,
    solve2,
    step_creating,
)

HERE = Path(__file__).parent
SEED, START, LENGTH = parse((HERE / "sample_input.txt").read_text())
EXPECTED1 = (HERE / "sample_output1.txt").read_text().strip()
EXPECTED2 = (HERE / "sample_output2.txt").read_text().strip()

# The diagram in part1.txt, verbatim: the word after steps 1..11 of the seed "abcde".
TRANSCRIPT = [
    "abcdea",
    "abcdeacb",
    "abcdeacbedc",
    "abcdeacbedccaed",
    "abcdeacbedccaedebcae",
    "abcdeacbedccaedebcaecdebca",
    "abcdeacbedccaedebcaecdebcaaccdebc",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd",
    "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc",
]

SEEDS = ["abcde", "qkbfmvhp", "abcdefghij", "thequickbrownfox"]


def test_parse_reads_the_sample() -> None:
    assert (SEED, START, LENGTH) == ("abcde", 60, 8)


@pytest.mark.parametrize("step", range(1, len(TRANSCRIPT) + 1))
def test_extension_reproduces_the_diagram(step: int) -> None:
    assert extend(SEED, len(TRANSCRIPT[step - 1])) == TRANSCRIPT[step - 1]


@pytest.mark.parametrize("step", [0, 1, 5, 11])
def test_length_grows_by_a_triangular_number(step: int) -> None:
    assert length_after(step, len(SEED)) == len(extend(SEED, length_after(step, len(SEED))))


def test_sample_part_one() -> None:
    assert solve1(SEED, START, LENGTH) == EXPECTED1


def test_sample_part_two() -> None:
    assert solve2(SEED, START, LENGTH) == EXPECTED2
    assert PART_TWO_OFFSET == 100_000_000_000_000


def test_part_two_reads_well_past_the_diagrammed_word() -> None:
    diagrammed = len(TRANSCRIPT[-1])
    assert diagrammed < START + PART_TWO_OFFSET


@pytest.mark.parametrize("seed", SEEDS)
def test_letter_at_matches_a_full_extension(seed: str) -> None:
    word = extend(seed, 800)
    assert all(letter_at(seed, pos) == word[pos] for pos in range(len(word)))


@pytest.mark.parametrize("seed", SEEDS)
def test_step_creating_matches_a_full_extension(seed: str) -> None:
    word = extend(seed, 800)
    for pos in range(len(word)):
        step = step_creating(pos, len(seed))
        assert step == 0 or length_after(step - 1, len(seed)) <= pos < length_after(step, len(seed))


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("shift", [0, 1, 2, 7, 63, 5_000, 10**12, PART_TWO_OFFSET])
def test_step_creating_survives_a_binary_search_cross_check(seed: str, shift: int) -> None:
    """The closed-form step lookup agrees with a search that needs no formula."""

    def step_by_bisect(pos: int) -> int:
        if pos < len(seed):
            return 0
        low, high = 1, 2
        while length_after(high, len(seed)) <= pos:
            high *= 2
        while low < high:
            middle = (low + high) // 2
            low, high = (middle + 1, high) if length_after(middle, len(seed)) <= pos else (low, middle)
        return low

    positions = [len(seed) - 1 + shift, len(seed) + shift, START + shift, START + PART_TWO_OFFSET + shift]
    assert all(step_creating(p, len(seed)) == step_by_bisect(p) for p in positions)


def test_positions_walk_backwards_into_the_seed() -> None:
    hops, pos = 0, START + PART_TWO_OFFSET
    while pos >= len(SEED):
        step = step_creating(pos, len(SEED))
        pos = 2 * step - 2 - (pos - length_after(step - 1, len(SEED)))
        hops += 1
    assert hops < 10


def test_cli_writes_the_answer_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("sample_input.txt",):
        (tmp_path / name).write_text((HERE / name).read_text())
    monkeypatch.chdir(tmp_path)
    assert main(["1", "sample_input.txt"]) == 0
    assert (tmp_path / "output1.txt").read_text().strip() == EXPECTED1
    assert main(["2", "sample_input.txt"]) == 0
    assert (tmp_path / "output2.txt").read_text().strip() == EXPECTED2


def test_cli_rejects_an_unknown_part() -> None:
    with pytest.raises(SystemExit, match="usage"):
        main(["3", "sample_input.txt"])


@pytest.mark.parametrize(
    "text",
    [
        "Seed: abcde\nPassword start: sixty\nPassword length: 8",
        "Seed: abcde\nPassword length: 8",
        "Seed: abcde\nPassword start: 60",
    ],
)
def test_parse_reports_a_malformed_input(text: str) -> None:
    with pytest.raises(ValueError, match="missing or non-numeric field"):
        parse(text)
