#!/usr/bin/env python3
"""Day 3 Part 2: Count squares at any rotation with trees at all four corners."""

import sys

from test_samples import part2_samples


def count_rotated_squares(grid: list[str]) -> int:
    """Count squares (any rotation) where all four corners are trees.

    For each pair of trees, compute the two possible squares where they
    form an edge. Each square is counted 4 times (once per edge), so
    divide the total by 4.
    """
    if not grid or not grid[0]:
        return 0

    trees = set()
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == '#':
                trees.add((r, c))

    trees_list = list(trees)
    count = 0

    # Iterate over all unordered pairs of trees
    for i in range(len(trees_list)):
        r1, c1 = trees_list[i]
        for j in range(i + 1, len(trees_list)):
            r2, c2 = trees_list[j]

            # Vector from p1 to p2
            dr = r2 - r1
            dc = c2 - c1

            # Two perpendicular directions: (-dc, dr) and (dc, -dr)
            # Square 1: using perpendicular (-dc, dr)
            r3 = r2 - dc
            c3 = c2 + dr
            r4 = r1 - dc
            c4 = c1 + dr
            if (r3, c3) in trees and (r4, c4) in trees:
                count += 1

            # Square 2: using perpendicular (dc, -dr)
            r3 = r2 + dc
            c3 = c2 - dr
            r4 = r1 + dc
            c4 = c1 - dr
            if (r3, c3) in trees and (r4, c4) in trees:
                count += 1

    # Each square is counted 4 times (once for each edge)
    return count // 4


def main() -> None:
    # Validate against samples
    print("Validating against Part 2 samples...")
    for i, (grid, expected) in enumerate(part2_samples, 1):
        result = count_rotated_squares(grid)
        status = "✓" if result == expected else "✗"
        print(f"  Sample {i}: {status} (expected {expected}, got {result})")
        if result != expected:
            sys.exit(1)

    # Process actual input
    print("\nProcessing input.txt...")
    try:
        with open("input.txt") as f:
            grid = f.read().splitlines()
    except FileNotFoundError:
        print("Error: input.txt not found")
        sys.exit(1)

    result = count_rotated_squares(grid)
    print(f"Answer: {result}")

    # Write to output2.txt
    try:
        with open("output2.txt", "w") as f:
            f.write(f"{result}\n")
        print("Result written to output2.txt")
    except OSError as e:
        print(f"Error writing output2.txt: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
