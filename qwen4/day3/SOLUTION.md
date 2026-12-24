# Day 3: Foggy Forest - Solution Documentation

## Problem Summary

This problem involves counting squares in a forest map where trees are represented by `#` and ground by `.`. The challenge has two parts:

- **Part 1**: Count axis-aligned squares (grid-aligned) where all four corners contain trees.
- **Part 2**: Count squares at any rotation where all four corners contain trees.

## Input

- Grid dimensions: 141 × 141
- Number of trees: 1,536

## Solutions

### Part 1: Axis-Aligned Squares

**Algorithm**: For each tree as a potential top-left corner, iterate through all valid side lengths and check if the other three corners are also trees.

**Key Insights**:
- Each axis-aligned square has a unique top-left corner (minimum row and column).
- For a top-left corner at (r, c) and side length s, the other corners are at (r, c+s), (r+s, c), and (r+s, c+s).
- This approach counts each square exactly once.

**Time Complexity**: O(trees × max_side_length) = O(1,536 × 141) ≈ 216,000 operations

**Result**: 349 squares

### Part 2: Rotated Squares

**Algorithm**: For each pair of trees, compute the two possible squares where they form an edge. Each square is counted 4 times (once per edge), so divide the total by 4.

**Key Insights**:
- For two points p1 and p2 forming an edge, the perpendicular vectors are (-dc, dr) and (dc, -dr) where (dr, dc) is the vector from p1 to p2.
- Each square has 4 edges, so it's counted 4 times in the enumeration.
- This approach handles both axis-aligned and rotated squares uniformly.

**Time Complexity**: O(trees²) = O(1,536²) ≈ 2.36 million pairs, with 2 checks per pair

**Result**: 1,862 squares

## Validation

Both solutions were validated against all provided sample inputs:
- Part 1: 10/10 samples passed
- Part 2: 8/8 samples passed

## Performance

| Part | Time (seconds) | Memory Delta (KB) | Result |
|------|----------------|-------------------|--------|
| 1    | 0.003          | 0                 | 349    |
| 2    | 0.152          | 0                 | 1,862  |

## Files

- `solve_part1.py`: Part 1 solution
- `solve_part2.py`: Part 2 solution
- `test_samples.py`: Sample test cases for validation
- `measure_performance.py`: Performance measurement script
- `input.txt`: Input data
- `output1.txt`: Part 1 result (349)
- `output2.txt`: Part 2 result (1,862)
- `performance.txt`: Performance measurements

## Implementation Details

Both solutions use pure Python with no external dependencies. The implementations are elegant and efficient:

1. **Set-based storage**: Trees are stored in a set for O(1) lookup.
2. **Vector arithmetic**: Part 2 uses simple vector arithmetic to compute perpendicular directions.
3. **Canonical counting**: Both solutions avoid double-counting through careful iteration strategies.

The solutions are readable, maintainable, and performant for the given input size.