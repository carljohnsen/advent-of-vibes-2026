#!/usr/bin/env python3
"""Measure performance of both solutions."""

import resource
import sys
import time

from solve_part1 import count_axis_aligned_squares
from solve_part2 import count_rotated_squares


def main() -> None:
    try:
        with open("input.txt") as f:
            grid = f.read().splitlines()
    except FileNotFoundError:
        print("Error: input.txt not found")
        sys.exit(1)

    # Measure Part 1
    print("Measuring Part 1...")
    start_time = time.perf_counter()
    start_memory = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result1 = count_axis_aligned_squares(grid)
    end_time = time.perf_counter()
    end_memory = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    part1_time = end_time - start_time
    part1_memory = end_memory - start_memory

    print(f"Part 1 result: {result1}")
    print(f"Part 1 time: {part1_time:.3f} seconds")
    print(f"Part 1 memory delta: {part1_memory} KB")

    # Measure Part 2
    print("\nMeasuring Part 2...")
    start_time = time.perf_counter()
    start_memory = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    result2 = count_rotated_squares(grid)
    end_time = time.perf_counter()
    end_memory = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    part2_time = end_time - start_time
    part2_memory = end_memory - start_memory

    print(f"Part 2 result: {result2}")
    print(f"Part 2 time: {part2_time:.3f} seconds")
    print(f"Part 2 memory delta: {part2_memory} KB")

    # Write performance data to file
    try:
        with open("performance.txt", "w") as f:
            f.write("Part 1:\n")
            f.write(f"  Time: {part1_time:.3f} seconds\n")
            f.write(f"  Memory: {part1_memory} KB\n")
            f.write(f"  Result: {result1}\n")
            f.write("\nPart 2:\n")
            f.write(f"  Time: {part2_time:.3f} seconds\n")
            f.write(f"  Memory: {part2_memory} KB\n")
            f.write(f"  Result: {result2}\n")
        print("\nPerformance data written to performance.txt")
    except OSError as e:
        print(f"Error writing performance.txt: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
