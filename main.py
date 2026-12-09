# 64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.
# Python 3.13, standard library only.
#
# Reads the batch from /input/<id>.in (MAKEFUN_INPUT_DIR when the harness
# sets it) and writes one answer per maze to /output/<id>.out
# (MAKEFUN_OUTPUT_DIR when set). When no input directory is present it
# reads standard input and writes to standard output (the public sample
# check); in grading standard input is closed and only the files count.
#
# Method: bidirectional breadth-first search over a flat grid padded with
# walls, expanding one layer from S and then one layer from E, strictly
# alternating. The first time the two searches touch, the sum of the two
# layer depths is the shortest path: expanding layer by layer from both
# ends, any touch found earlier would already be a path at least as long,
# and the middle of a shortest path is always found first. Unreachable
# mazes end as soon as the smaller side (e.g. an exit walled into a small
# pocket) runs out of cells, instead of flooding the whole grid. Walls are
# marked once in the side array, so each neighbour costs one byte lookup
# instead of a wall check plus a side check, and layer depths are kept in
# counters rather than re-read from the distance array.

import os
import sys

# Translation table for the wall-marking pass: '#' (35) -> 3, all else -> 0.
_WALL_TAB = bytes(3 if i == 35 else 0 for i in range(256))


def solve(rows, R, C):
    W = C + 2
    grid = bytearray(b'#' * ((R + 2) * W))
    s = e = -1
    for r, row in enumerate(rows):
        if len(row) < C:
            row = row + b'#' * (C - len(row))
        base = (r + 1) * W + 1
        grid[base:base + C] = row[:C]
        j = row.find(b'S')
        if j >= 0:
            s = base + j
        j = row.find(b'E')
        if j >= 0:
            e = base + j
    n = len(grid)
    # Mark walls as side 3 in one C-level translate pass: the inner loop
    # then needs a single side[v] lookup per neighbour instead of a grid
    # check plus a side check (a wall, the S side and the E side are all
    # told apart by that one byte), and the grid itself is never touched
    # again. A Python-level marking loop would cost more than it saves
    # on pocket mazes, where the search itself ends almost immediately.
    side = bytearray(grid.translate(_WALL_TAB))
    side[s] = 1
    side[e] = 2
    dist = [0] * n
    qs = [s]
    qe = [e]
    ds = 0
    de = 0
    while qs and qe:
        # One layer out from S.
        ds += 1
        nq = []
        ap = nq.append
        for u in qs:
            v = u - 1
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = ds
                ap(v)
            elif sv == 2:
                return ds + dist[v]
            v = u + 1
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = ds
                ap(v)
            elif sv == 2:
                return ds + dist[v]
            v = u - W
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = ds
                ap(v)
            elif sv == 2:
                return ds + dist[v]
            v = u + W
            sv = side[v]
            if sv == 0:
                side[v] = 1
                dist[v] = ds
                ap(v)
            elif sv == 2:
                return ds + dist[v]
        qs = nq
        if not qs:
            break
        # One layer out from E.
        de += 1
        nq = []
        ap = nq.append
        for u in qe:
            v = u - 1
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = de
                ap(v)
            elif sv == 1:
                return de + dist[v]
            v = u + 1
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = de
                ap(v)
            elif sv == 1:
                return de + dist[v]
            v = u - W
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = de
                ap(v)
            elif sv == 1:
                return de + dist[v]
            v = u + W
            sv = side[v]
            if sv == 0:
                side[v] = 2
                dist[v] = de
                ap(v)
            elif sv == 1:
                return de + dist[v]
        qe = nq
    return -1


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    out_path = None
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), 'rb') as f:
            data = f.read()
        stem = name[:-3] if name.endswith('.in') else name
        out_path = os.path.join(out_dir, stem + '.out')
    else:
        data = sys.stdin.buffer.read()
    if not data.strip():
        blob = b''
    else:
        lines = data.split(b'\n')
        t = int(lines[0])
        i = 1
        out = []
        for _ in range(t):
            r, c = lines[i].split()
            R, C = int(r), int(c)
            i += 1
            out.append(str(solve(lines[i:i + R], R, C)))
            i += R
        blob = ('\n'.join(out) + '\n').encode()
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, 'wb') as f:
            f.write(blob)
    else:
        sys.stdout.buffer.write(blob)


main()
