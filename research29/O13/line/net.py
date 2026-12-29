"""Finite probes in an arbitrarily perturbed vertex cone, including exit edges."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "certificate"))
from sat import act, wall, I, F
from functools import cache
from collections import defaultdict
from operator import add


class Gates:
    def __init__(self, B):
        self.B = B
        self.n = 1
        self.cnf = [[1]]
        self.front = {}
        self.back = {}
        self.memo = {}

    def new(self):
        self.n += 1
        return self.n

    def ge(self, a, b, strict=False):
        if not a and not b:
            return -1 if strict else 1
        if max(a, b) <= 0:
            return -1
        if min(a, b) >= 0:
            return 1
        if b < 0:
            return -self.ge(-a, -b, not strict)
        key = (F(-a, b), strict)
        if key not in self.front:
            self.front[key] = self.new()
        return self.front[key]

    def lt(self, a, b, strict=True):
        # a*s+b*t < N (or <=N in the outward perturbation).
        if all(x * 10 <= 13 * y for x, y in zip((a, b), self.B)):
            return 1
        k = (a, b, strict)
        if k not in self.back:
            self.back[k] = self.new()
        return self.back[k]

    def close(self):
        for (a, b, st), x in self.back.items():
            for (c, d, oth), y in self.back.items():
                if x == y:
                    continue
                e = self.ge(c - a, d - b, st and not oth)
                if e != -1:
                    self.cnf.append([-e, -y, x])
        items = [self.front[k] for k in sorted(self.front)]
        for x, y in zip(items, items[1:]):
            self.cnf.append([x, -y])

    def value(self, ex):
        E = frozenset(x for x in ex if x != 1)
        if not E:
            return 1
        if -1 in E:
            return -1
        if len(E) == 1:
            return next(iter(E))
        if E not in self.memo:
            v = self.new()
            self.memo[E] = v
            self.cnf.extend([[-v, x] for x in sorted(E)])
            self.cnf.append([v] + [-x for x in sorted(E)])
        return self.memo[E]


def depthvec(u):
    return tuple(-x // 2 for x in wall(u))


def build(
    R,
    steps,
    cut,
):
    assert len(R) == 2
    B = tuple(max(r[::3]) for r in R)
    M = Gates(B)
    D = defaultdict(list)
    for h in range(48):
        k = tuple(
            tuple(z for r in R for z in depthvec(act(I[h], r[3 * j : 3 * j + 3])))
            for j in range(3)
        )
        D[k].append(h)
    assert len(D) == 12
    sub = []
    for v, H in D.items():
        for i in range(3):
            sub.append((i, H, [tuple(a - b for a, b in zip(x, v[i])) for x in v]))

    @cache
    def exists(q):
        C = []
        for j in range(4):
            x, y = q[j], q[j + 4]
            e = M.ge(x, y)
            if e == -1:
                return -1
            C.append(e)
            C.append(M.lt(x, y))
        return M.value(C)

    z = (0,) * 8
    pts = [z]
    ids = {z: 0}
    dist = [0]
    rows = []
    var = {}
    edge = []
    for k, q in enumerate(pts):
        inside = exists(q)
        assert inside != -1
        row = [[0] * 48 for _ in range(3)] + [[-inside if inside != 1 else 0]]
        if k == 0:
            assert inside == 1
        rows.append(row)
        for i, H, delta in sub:
            nodes = [tuple(map(add, q, j)) for j in delta]
            use = [exists(u) for u in nodes]
            if -1 in use:
                continue
            key = nodes[0], H[0]
            if key not in var:
                vals = [M.new() for _ in H]
                var[key] = vals
                edge.append((nodes, vals, use))
            for h, v in zip(H, var[key]):
                row[i][h] = v
            if dist[k] >= steps:
                continue
            for u in nodes:
                if u in ids:
                    continue
                if k and sum(u) * 100 > cut * 2 * sum(B):
                    continue
                ids[u] = len(pts)
                pts.append(u)
                dist.append(dist[k] + 1)
    for nodes, vals, use in edge:
        for q, w in zip(nodes, use):
            if q not in ids and w != 1:
                for v in vals:
                    M.cnf.append([-v, w])
    exists.cache_clear()
    M.close()
    return rows, M, pts
