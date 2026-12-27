"""Optimal 15-puzzle solver: A* guided by additive pattern databases.

Three disjoint 5-tile pattern databases (tiles {1,2,3,6,7}, {4,8,11,12,15},
{5,9,10,13,14}, each with the blank) give an admissible heuristic: a move
slides one tile, so it is charged to exactly one table. Tables are stored
in table.txt as base85-encoded lzma of (table value - group Manhattan sum),
one line per table, and unpacked once per run.

Input: the single file in /input (boards of 16 integers, one after
another); answers go to /output/<same id>.out, one integer per board.
With no /input directory (local sample check), reads stdin and prints.
"""
import base64
import heapq
import lzma
import os
import sys

GROUPS = ((1, 2, 3, 6, 7), (4, 8, 11, 12, 15), (5, 9, 10, 13, 14))
TABLE_SIZE = 5765760  # P(16, 6): positions of 5 tiles plus the blank

NEIGH = []
for _i in range(16):
    _r, _c = divmod(_i, 4)
    _ns = []
    if _r > 0:
        _ns.append(_i - 4)
    if _r < 3:
        _ns.append(_i + 4)
    if _c > 0:
        _ns.append(_i - 1)
    if _c < 3:
        _ns.append(_i + 1)
    NEIGH.append(tuple(_ns))

GOAL_STATE = 0
for _i in range(15):
    GOAL_STATE |= (_i + 1) << (4 * _i)

# tile -> (group index, nibble shift of its position inside the group key)
TILE_GS = [None] * 16
for _gi, _g in enumerate(GROUPS):
    for _j, _t in enumerate(_g):
        TILE_GS[_t] = (_gi, 20 - 4 * _j)

# Manhattan distance of each tile from each cell to its home cell.
MD = [[0] * 16 for _ in range(16)]
for _t in range(1, 16):
    _gr, _gc = divmod(_t - 1, 4)
    for _p in range(16):
        MD[_t][_p] = abs(_p // 4 - _gr) + abs(_p % 4 - _gc)


def load_tables():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "table.txt")
    with open(path, "rb") as fh:
        lines = fh.read().split()
    return [lzma.decompress(base64.b85decode(line)) for line in lines]


TABLES = load_tables()
CACHES = ({}, {}, {})  # group-key -> value, kept across boards of a file


def solve(board):
    """Minimum number of single-tile slides to reach the solved board."""
    pos = [0] * 16
    state = 0
    for i, t in enumerate(board):
        pos[t] = i
        state |= t << (4 * i)
    keys = []
    for g in GROUPS:
        k = pos[0]
        for j, t in enumerate(g):
            k |= pos[t] << (20 - 4 * j)
        keys.append(k)
    caches = CACHES

    def group_value(gi, key):
            v = caches[gi].get(key)
            if v is None:
                p0 = (key >> 20) & 15
                p1 = (key >> 16) & 15
                p2 = (key >> 12) & 15
                p3 = (key >> 8) & 15
                p4 = (key >> 4) & 15
                b = key & 15
                r = p0
                r = r * 15 + p1 - (p0 < p1)
                r = r * 14 + p2 - (p0 < p2) - (p1 < p2)
                r = r * 13 + p3 - (p0 < p3) - (p1 < p3) - (p2 < p3)
                r = r * 12 + p4 - (p0 < p4) - (p1 < p4) - (p2 < p4) - (p3 < p4)
                r = r * 11 + b - (p0 < b) - (p1 < b) - (p2 < b) - (p3 < b) - (p4 < b)
                g = GROUPS[gi]
                v = TABLES[gi][r] + MD[g[0]][p0] + MD[g[1]][p1] + MD[g[2]][p2] \
                    + MD[g[3]][p3] + MD[g[4]][p4]
                caches[gi][key] = v
            return v

    # A* with depth-first tie-breaking among equal f (larger g first),
    # which reaches the goal after far fewer expansions on this puzzle.
    gv = [group_value(0, keys[0]), group_value(1, keys[1]), group_value(2, keys[2])]
    heap = [(sum(gv), 0, state, pos[0], keys[0], keys[1], keys[2], gv[0], gv[1], gv[2])]
    best = {state: 0}
    push = heapq.heappush
    pop = heapq.heappop
    while heap:
        _f, negg, s, b, k0, k1, k2, gv0, gv1, gv2 = pop(heap)
        g = -negg
        if g > best.get(s, 999):
            continue
        if s == GOAL_STATE:
            return g
        ng = g + 1
        for nb in NEIGH[b]:
            tile = (s >> (4 * nb)) & 15
            ns = s ^ (tile << (4 * b)) ^ (tile << (4 * nb))
            if ng < best.get(ns, 999):
                best[ns] = ng
                gi, shift = TILE_GS[tile]
                bd = b ^ nb
                nk = [k0 ^ bd, k1 ^ bd, k2 ^ bd]
                nk[gi] ^= bd << shift
                # Only the moved tile's group can change value: the other
                # groups see a blank move, a 0-cost edge in their tables.
                ngv = [gv0, gv1, gv2]
                ngv[gi] = group_value(gi, nk[gi])
                push(heap, (ng + sum(ngv), -ng, ns, nb, nk[0], nk[1], nk[2],
                            ngv[0], ngv[1], ngv[2]))
    return -1  # unsolvable board; the brief guarantees solvable inputs


def answers(text):
    nums = [int(x) for x in text.split()]
    if len(nums) < 16:
        return []
    return [str(solve(nums[i:i + 16])) for i in range(0, len(nums) - 15, 16)]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join(in_dir, name), "r", encoding="utf-8") as fh:
                out = answers(fh.read())
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write("\n".join(out) + "\n")
            return
    sys.stdout.write("\n".join(answers(sys.stdin.read())) + "\n")


if __name__ == "__main__":
    main()
