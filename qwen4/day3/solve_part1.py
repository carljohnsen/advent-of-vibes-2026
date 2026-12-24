#!/usr/bin/env python3
"""Day 3 Part 1: Count grid-aligned squares with trees at all four corners."""

import sys

from test_samples import part1_samples


def count_axis_aligned_squares(grid: list[str]) -> int:
    """Count squares where all four corners are trees (axis-aligned only).

    Each square is identified by its top-left corner and side length.
    For each tree as potential top-left, check all valid side lengths.
    """
    if not grid or not grid[0]:
        return 0

    rows = len(grid)
    cols = len(grid[0])
    trees = set()

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == '#':
                trees.add((r, c))

    count = 0
    for r, c in trees:
        # Try all possible side lengths for squares with top-left at (r, c)
        for s in range(1, min(rows - r, cols - c)):
            # Check other three corners: (r, c+s), (r+s, c), (r+s, c+s)
            if (r, c + s) in trees and (r + s, c) in trees and (r + s, c + s) in trees:
                count += 1

    return count


def main() -> None:
    # Validate against samples
    print("Validating against Part 1 samples...")
    for i, (grid, expected) in enumerate(part1_samples, 1):
        result = count_axis_aligned_squares(grid)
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

    result = count_axis_aligned_squares(grid)
    print(f"Answer: {result}")

    # Write to output1.txt
    try:
        with open("output1.txt", "w") as f:
            f.write(f"{result}\n")
        print("Result written to output1.txt")
    except OSError as e:
        print(f"Error writing output1.txt: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
