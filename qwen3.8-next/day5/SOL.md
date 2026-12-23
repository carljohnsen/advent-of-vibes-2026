# Day 5: Rhythmic Factory — solution write-up

**Answers:** part 1 = `14771` (in [`output1.txt`](output1.txt)), part 2 = `43203833` (in [`output2.txt`](output2.txt))

## Model

A fancy microwave is a transition system, and every button is a pure function
from the displayed value to the next one — so the whole puzzle input compiles to
a list of `Callable[[int], int]`:

| label | function | note |
| --- | --- | --- |
| `[A]` | `read(f"{screen}{text}")` | string concatenation *is* the append rule: `int("0" + "3") == 3` gives the "a screen showing 0 is replaced" behaviour for free |
| `[*A]` | `screen * factor` | |
| `[/A]` | `screen // divisor` | floor division, as asked |
| `[A->B]` | `read(str(screen).replace(src, dst))` | digit rewrite; `int()` also collapses the leading zeros a rewrite can expose (`101 --[1->0]--> 1`) |
| `[oct]` | `read(format(screen, "o"))` | read the octal digits back as a decimal number |
| `[bksp]` | `screen // 10` | `5 // 10 == 0` covers the "one digit becomes 0" rule |

`read()` is the single place where a digit string becomes a number again, so the
only `int()` call in the program sits in one guarded seam, and `parse()` reads its
`[*A]` / `[/A]` operands through it too.

Because both parts only ask *which values* are reachable (never how), the
search needs no path tracking: expand a frontier of values, drop everything
already `seen`, repeat.

```python
seen = {0}
frontier = seen
depth = 0
while frontier and (presses is None or depth < presses):
    frontier = {press(b, screen) for screen in frontier for b in buttons} - seen
    seen |= frontier
    depth += 1
```

One function serves both parts:

- **part 1** — `reachable(buttons, presses=3)`: three breadth-first layers.
  Dropping already-seen values per layer is safe because every value's shortest
  press sequence reaches it, so pruning never loses a value.
- **part 2** — `reachable(buttons, digits=4)`: no press limit, so the loop runs
  until the frontier is empty, i.e. to a fixpoint. The screen width turns the
  state space finite (`0 … 9999`), which is what makes "any number of presses"
  decidable at all. The safety feature is modelled as a clamp inside `press()`:
  a result with more than four digits (`result >= 10**digits`) leaves the screen
  untouched — including for `[oct]`, since `9999 -> 23357` would overflow.

## Files

| file | role |
| --- | --- |
| [`day05.py`](day05.py) | the whole solution, stdlib-only, doctested; `python3 day05.py [input] [1 2]` |
| [`sample_input.txt`](sample_input.txt) | the example microwave `[9] [*9] [/2] [1->9] [oct] [bksp]` |
| [`sample_output.txt`](sample_output.txt) | expected sample answers `4268` / `35332647` |
| [`input.txt`](input.txt) | puzzle input (9 buttons, no `[*11]`-style multi-digit operands) |
| [`output1.txt`](output1.txt), [`output2.txt`](output2.txt) | final answers |

## Validation

```console
$ python3 -m doctest day05.py                 # 22 values / 4268 and 35332647 on the example
$ python3 day05.py sample_input.txt | diff -u sample_output.txt -
$ python3 day05.py input.txt                  # 14771, 43203833
```

The samples from both problem texts are also doctests inside the module, so the
sample check runs as part of the doctest suite. Beyond them, part 1 was
cross-checked against a completely independent brute force that evaluates
*every* sequence of at most three presses (`itertools.product`) instead of
breadth-first layers, for the sample and the real input — the two value sets
agree exactly at every depth 0–3. For part 2 the returned set was verified
closed under all nine buttons (every button applied to every reachable value
either stays in the set or is a value the four-digit clamp rejects), so the
fixpoint really is one, and the largest reachable value is `9999` as expected.

## Results

| | distinct reachable values | answer | CPU time | heap (`tracemalloc` peak) |
| --- | --- | --- | --- | --- |
| part 1 | 88 | `14771` | 0.02 ms | 17 KiB |
| part 2 | 9114 of the 10000 screens | `43203833` | 10.2 ms | 1.33 MiB |

Wall clock and memory for the whole process (`/usr/bin/time`, CPython 3.12.3, best
of three identical runs; time is dominated by interpreter start-up):

```console
$ /usr/bin/time -f "wall=%es maxrss=%MkiB" python3 day05.py input.txt 1 2
14771
43203833
wall=0.02s maxrss=13172kiB     # 0.02 s / 13.2 MiB, twice more: 0.02 s / 13.3 MiB, 0.02 s / 13.3 MiB
$ /usr/bin/time -f "bare python: wall=%es maxrss=%MkiB" python3 -c pass
bare python: wall=0.00s maxrss=10288kiB   # interpreter baseline: 10.1 MiB
```

So ~0.02 s wall and ~13 MiB peak RSS end to end, of which ~3 MiB is the solution
itself and 10 MiB is the interpreter. Complexity is `O(B^3)` for part 1 and
`O(B · 10^4)` button evaluations for part 2 (`B` = number of buttons, 9 here), with
memory bounded by the same counts.

## Checks

`pyright`, `ruff` (`check` + `format`) and the two configured Python language
servers (`python`, `python-jedi`) report no errors and no warnings for
`day05.py` — a full LSP + runner sweep (`lens_diagnostics source=lsp mode=full`) returns:

```
Files checked: 1
Total diagnostics: 0
Concurrency: 8
Outcomes: clean=1, findings=0, unsupported=0, unavailable=0, failed=0, too_large=0, inconclusive=0

No diagnostics found.
```

The `int()/float() without try/except` advisory from the `ast-grep` runner is
avoided by construction (all string→number parsing goes through the guarded
`read()`), so no findings needed suppressing.
