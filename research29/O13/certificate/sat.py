"""Check a finite list of probes in edge-collinear cases.
Masks only encode orientations, all cells are arbitrary finite polyhedra.
"""

from geometry import *
from fractions import Fraction as F
from pysat.solvers import Solver
import time


def wall(q):
    return tuple(q[0] + a * q[1] + b * q[2] for a, b in product((1, -1), repeat=2))


def cloud(m, e):
    return [
        (-i, j, k)
        for i in range(m + 1)
        for j in range(-i, i + 1)
        for k in range(abs(j) - i, i + 1 - abs(j), 2)
        if i + abs(j) + abs(k) <= 2 * e
    ]


def probes(R, d, ratio, offset=0):
    m = [max(v[0], v[3], v[6]) for v in R]
    multi = len(R) > 1
    for Q in product(*(cloud(min(d, int(F(ratio) * b)), int(F(ratio) * b)) for b in m)):
        if multi and sum(-q[0] for q in Q) > d + offset:
            continue
        yield Q


def ends(H):
    return [i for i in range(48) if H >> i & 1]


def act(h, v):
    return tuple(
        sum((1 if g > 0 else -1) * w for w, g in zip(v, G[h]) if abs(g) == i)
        for i in (1, 2, 3)
    )


def check(R, d, ratio, offset=0):
    pts = list(probes(R, d, ratio, offset))
    D = []
    for j in range(3):
        V = [r[j * 3 : j * 3 + 3] for r in R]
        D.append([tuple(act(I[h], v) for v in V) for h in range(48)])
    rows = []
    var = {}
    legal = {}
    for q in pts:
        c = []
        for i in range(3):
            M = []
            for h in range(48):
                p = tuple(
                    tuple(a - b for a, b in zip(x, y)) for x, y in zip(q, D[i][h])
                )
                if (p, h) not in var:
                    ok = True
                    for j in range(3):
                        N = [
                            wall(tuple(a + b for a, b in zip(x, y)))
                            for x, y in zip(p, D[j][h])
                        ]
                        if any(min(y) >= 0 and max(y) > 0 for y in zip(*N)):
                            ok = False
                            break
                    var[p, h] = len(var) + 1 if ok else 0
                M.append(var[p, h])
            c.append(M)
        rows.append(c)
    return rows


def test(rows, S, backend, cap, formula=None):
    # Block variables identify equal orientation subsets A_i h.
    # Given an index (i,p) exactly one of its labels fills any selected block.
    maps = []
    for i, w in enumerate(S):
        b = {}
        for h in range(48):
            key = right(ends(w), h)
            b.setdefault(key, []).append(h)
        maps.append(list(b.items()))
    n = max(max(M) for row in rows for M in row)
    with Solver(name=backend) as sol:
        if formula:
            n, clauses = formula
            sol.append_formula(clauses)

        def ex(L):
            sol.add_clause(L)
            for x, y in combinations(L, 2):
                sol.add_clause([-x, -y])

        for row in rows:
            R = [[] for _ in range(48)]
            if len(row) == 4 and row[3][0]:
                R = [[row[3][0]] for _ in range(48)]
            for i, M in enumerate(row[:3]):
                for k, H in maps[i]:
                    L = [M[h] for h in H if M[h]]
                    if not L:
                        continue
                    if len(L) == 1:
                        v = L[0]
                    else:
                        n += 1
                        v = n
                        ex(L + [-v])
                    for g in k:
                        R[g].append(v)
            for L in set(tuple(q) for q in R):
                ex(list(L))
            if sol.get_status() is False:
                return False
        if cap:
            sol.conf_budget(cap)
            return sol.solve_limited()
        return sol.solve()


def cone_network(R, depth, cut, lower=F(13, 10)):
    """Jointly impose all 48 targets, permitting only *whole* positions to be empty."""
    z = tuple(0 for r in R for j in range(3))
    bounds = [max(r[::3]) for r in R]

    def out(q):
        signs = [wall(q[i : i + 3]) for i in range(0, len(q), 3)]
        return any(min(t) >= 0 and max(t) > 0 for t in zip(*signs))

    def certain(q):
        return all(
            q[i] + abs(q[i + 1]) + abs(q[i + 2]) <= 0
            and -q[i] + abs(q[i + 1]) + abs(q[i + 2]) <= 2 * lower * b
            for i, b in zip(range(0, len(q), 3), bounds)
        )

    D = [
        [
            tuple(a for r in R for a in act(I[h], r[3 * j : 3 * j + 3]))
            for h in range(48)
        ]
        for j in range(3)
    ]
    pairs = [
        [
            [tuple(b - a for a, b in zip(D[i][h], D[j][h])) for j in range(3)]
            for h in range(48)
        ]
        for i in range(3)
    ]
    T = [list(dict.fromkeys(tuple(v) for v in Di)) for Di in pairs]
    legal = {}

    def loc(q, step):
        if (q, step) not in legal:
            v = tuple(a + b for a, b in zip(q, step))
            legal[q, step] = None if out(v) else v
        return legal[q, step]

    pts = {z}
    frontier = pts.copy()
    for _ in range(depth):
        V = set()
        for q in frontier:
            for H in T:
                for triple in H:
                    ends = [loc(q, y) for y in triple]
                    if all(e is not None for e in ends):
                        for v in ends:
                            if -100 * sum(v[::3]) <= cut * sum(bounds):
                                V.add(v)
        frontier = V - pts
        pts.update(V)
    rows = []
    ids = {}
    for q in sorted(pts):
        row = []
        for i in range(3):
            L = []
            for h in range(48):
                if any(loc(q, y) is None for y in pairs[i][h]):
                    L.append(0)
                else:
                    p = tuple(a - b for a, b in zip(q, D[i][h]))
                    L.append(ids.setdefault((p, h), len(ids) + 1))
            row.append(L)
        row.append([0 if certain(q) else ids.setdefault((q, 48), len(ids) + 1)])
        rows.append(row)
    return rows
