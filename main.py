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
# pocket) runs out of cells, instead of flooding the whole grid.

import os
import sys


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
    side = bytearray(n)
    side[s] = 1
    side[e] = 2
    dist = [0] * n
    qs = [s]
    qe = [e]
    g = grid
    while qs and qe:
        # One layer out from S.
        ds = dist[qs[0]] + 1
        nq = []
        ap = nq.append
        for u in qs:
            v = u - 1
            if g[v] != 35:
                sv = side[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif sv == 2:
                    return ds + dist[v]
            v = u + 1
            if g[v] != 35:
                sv = side[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif sv == 2:
                    return ds + dist[v]
            v = u - W
            if g[v] != 35:
                sv = side[v]
                if sv == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif sv == 2:
                    return ds + dist[v]
            v = u + W
            if g[v] != 35:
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
        de = dist[qe[0]] + 1
        nq = []
        ap = nq.append
        for u in qe:
            v = u - 1
            if g[v] != 35:
                sv = side[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif sv == 1:
                    return de + dist[v]
            v = u + 1
            if g[v] != 35:
                sv = side[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif sv == 1:
                    return de + dist[v]
            v = u - W
            if g[v] != 35:
                sv = side[v]
                if sv == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif sv == 1:
                    return de + dist[v]
            v = u + W
            if g[v] != 35:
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
