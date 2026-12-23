# Day 10: Icy Expanse — solutions

Files: `solution1.py`, `solution2.py` (pure Python 3, stdlib only), `sample.txt`
(the three example regions from the problem text), `output1.txt`, `output2.txt`
(final answers), `input.txt` (puzzle input).

Run either with `python3 solutionN.py [input.txt]`; each prints the per-region
answers and their product.

## Part 1 — one robot at a time (`solution1.py`)

Instructions go to a single robot, so the region's cost is simply the sum of
one shortest path per robot, with robots paired one-to-one to shelters.
(A robot temporarily blocking a corridor never raises the optimum: send that
robot onward first.) The sample regions give 28, 36, 48 — exactly the values
the problem text states — for a product of **48384**.

* BFS from each robot over path/shelter cells → distance to every shelter
  (unreachable pairs get a sentinel cost, since components are disconnected).
* Optimal robot↔shelter assignment via a bitmask DP over shelter subsets
  (`best[mask]` = cheapest way to have placed the first `popcount(mask)`
  robots into the shelters of `mask`). With ≤ 12 robots this is trivial.

**Input answer: 52 · 100 · 76 · 120 · 828 → product `39267072000`** (`output1.txt`)
— wall clock **0.01 s**, peak RSS **12.3 MB**.

## Part 2 — broadcast mode (`solution2.py`)

Every robot executes the same shared word; the goal is the shortest word that
leaves all robots on shelters simultaneously. The sample gives 21, 16, 34
(product 11424), and the first region's word comes out as
`RRRRDLLLLDDDDRRUURRDD` — the published sequence.

Joint-position BFS explodes (region 1 has twelve robots), so instead:

* **Decomposition.** A robot can never leave its connected component of
  walkable cells, and every component in the input holds exactly one robot:
  each robot is a tiny automaton (states = its component's cells, move = step
  or stay against walls, accepting = the shelter).
* **Pair tables.** For each pair of robots, a backward BFS from (shelter,
  shelter) over the product of the two automata gives the exact minimum number
  of broadcast instructions that parks that pair, from *any* pair of cells.
* **A\*.** Any word that parks all robots also parks any pair, so
  `h(state) = max over pairs` (single-robot distances double as pairs) is an
  admissible, consistent heuristic; A* over the joint state is optimal, and
  dead states (a pair that can never be parked together) are pruned by
  construction. For the twelve-robot region the pair tables are 17×17 and the
  search visits a few thousand states; for two robots the pair distance is the
  exact remaining cost, so A* only walks the optimal path — which makes the
  49×97 region finish in under a second.

Optimality is guaranteed by heuristic consistency (A* returns on generating
the goal); on top of that, every region's reconstructed word was re-checked by
an independent grid-level simulation: applying it to the raw map leaves every
robot on a shelter cell after exactly the reported number of instructions.

**Input answer: 29 · 24 · 35 · 67 · 553 → product `902562360`** (`output2.txt`)
— wall clock **0.96 s**, peak RSS **17.6 MB**.

## Results

| | sample | input (per region) | product | time | peak RSS |
|---|---|---|---|---|---|
| part 1 | 28 · 36 · 48 → 48384 ✓ | 52 · 100 · 76 · 120 · 828 | **39267072000** | 0.01 s | 12.3 MB |
| part 2 | 21 · 16 · 34 → 11424 ✓ | 29 · 24 · 35 · 67 · 553 | **902562360** | 0.96 s | 17.6 MB |
