#!/usr/bin/env python3
"""Validate both solvers against the problem-statement samples.

Part 1 sample: seed abcde, start 60, length 8  ->  dceacbed
Part 2 sample: same input, start shifted by 10^14  ->  edebcaac

Also cross-checks the part-2 position tracer against a brute-force
string build for every position of a moderately long extension.
"""

import solve1
import solve2


def main():
    seed, start, length = solve2.parse("sample1.txt")

    # Part 1 sample from the problem statement.
    assert solve1.extend_until("abcde", 11) == "abcdeacbedc"  # step diagram
    assert solve1.extend_until("abcde", 71) == (
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    )
    got = solve1.extend_until(seed, start + length - 1)[start - 1 : start + length - 1]
    assert got == "dceacbed", got

    # Part 2 sample from the problem statement.
    got = "".join(solve2.letter_at(seed, start + 10**14 + i) for i in range(length))
    assert got == "edebcaac", got

    # Cross-check: the traced letter equals the brute-force letter for
    # every position of a long extension of the real seed.
    real_seed = "qkbfmvhp"
    brute = solve1.extend_until(real_seed, 20000)
    for q in range(1, len(brute) + 1):
        assert solve2.letter_at(real_seed, q) == brute[q - 1], q

    print("all samples and cross-checks pass")


if __name__ == "__main__":
    main()
