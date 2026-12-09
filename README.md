# 64-Maze Blitz — fastest Python maze solver

![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)
![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/cryptokom-tech/maze-blitz-solver/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/cryptokom-tech/maze-blitz-solver/reward.svg)

A fast exact shortest-path solver for batches of grid mazes in a single
Python 3.13 program (`main.py`, standard library only), entered in
make.fun's
[64-Maze Blitz bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142).

## The task

For each maze in a batch, output the fewest 4-directional steps from `S`
to `E`, or `-1` if `E` cannot be reached. Input: line 1 is `T` (1–64);
each maze has a line `R C` followed by `R` lines of `C` characters
(`.`, `#`, `S`, `E`). Every hidden test must finish under 0.75 seconds;
among entries that pass every test, the least CPU time wins.

## How it works

The program reads the batch from `/input/<id>.in` and writes one answer
per maze to `/output/<id>.out` (the harness may pass those directories
through `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`; with no input
directory present it reads standard input and writes to standard output,
which is how the public sample check runs it).

Each maze is solved with a **bidirectional breadth-first search** over a
flat grid padded with walls, expanding one layer from `S` and then one
layer from `E`, strictly alternating. The first time the two searches
touch, the sum of the two layer depths is the shortest path. Searching
from both ends also ends unreachable mazes fast: when `E` is walled into
a small pocket, the `E` side runs out of cells in a few layers instead
of flooding the whole grid.

The grid is a `bytearray` (walls are `#`, everything else is open), the
frontier is a plain list used as a queue, and distances live in one
`list` of ints — no coordinate tuples, dicts, or sets on the hot path.

## Testing

- Public sample: `8`, `-1` (via standard input, as the listing shows).
- All 3 kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match
  their reference outputs byte for byte.
- `grade-local` on the kit: 3/3 cases, 100/100 points.
- Independent reference (plain BFS over `(row, column)` pairs):
  identical answers on the kit examples, on ~300 generated stress
  batches (open, dense-wall, serpentine, perfect-maze, room, cave and
  pocket shapes, up to 120×120), and on 3,000 random small mazes plus
  300 random multi-maze batches run through the finished program.
- Timings (local, Python 3.13, whole run including interpreter start):
  practice test (212,393 cells) 0.053 s; heaviest generated test
  (298,762 cells) 0.114 s — both far inside the 0.75 s cap per test.

## Candidates tried

Four solver variants were benchmarked on the practice test and the
generated suite before this one was picked:

| variant | practice (212k cells) | pocket test | long-path test |
| --- | --- | --- | --- |
| one-sided deque BFS | 0.042 s | 0.090 s | 0.071 s |
| bitset BFS (big-int layers) | 0.098 s | 0.094 s | 0.638 s |
| **bidirectional deque BFS** | **0.026 s** | **0.001 s** | 0.075 s |
| A\* (Manhattan heap) | 0.130 s | 0.186 s | — |

Bitset BFS loses on long serpentine paths (one layer per step, each a
wide big-int op); A\* loses because in an open grid every cell sits on
some shortest path, so the heap only adds overhead. Bidirectional BFS
wins on the practice test and crushes the unreachable-pocket shape.
