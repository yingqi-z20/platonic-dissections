"""Exact checks of one-ray and two-ray families with both corner sources."""

from forms import *
from sat import test, wall, act, F
from io import StringIO
from subprocess import run, PIPE
from functools import cache


def build(exe, ac, R, d, c):
    s = (
        "test "
        + str(ac)
        + " 0 1\n"
        + str(len(R))
        + " "
        + " ".join(map(str, sum(R, ())))
        + "\n"
    )
    output = run(
        [str(exe), str(d), str(c)], input=s, text=True, stdout=PIPE, check=True
    )
    it = StringIO(output.stdout)
    k, n, *force = map(int, next(it).split())
    rows = []
    P = []
    for line in it:
        z = list(map(int, line.split()))
        rows.append([z[:48], z[48:96], z[96:144], [z[144]]])
        P.append(tuple(z[145:]))
    assert k == len(rows)
    return rows, P, (n, [[]] if ac and len(force) != 8 else [[x] for x in force])


def grid(r, a, d, corner=0):
    e = 1 if any(sum(r[k : k + 3]) % 2 for k in (0, 3, 6)) else 2
    assert d * 2 < 13 * e

    def inside(u):
        return max(wall(u)) <= 0 and sum(u) <= -corner

    def ok(u, i, h):
        if not inside(u):
            return False
        if u != zero or a == 0:
            return True
        return i == 0 and ev(h, 1) == 1 or i == 2 and a != 4 and ev(h, 1) == a

    pts = [
        (-x, y, z)
        for x in range(d + 1)
        for y in range(-x, x + 1)
        for z in range(-x, x + 1)
        if inside((-x, y, z)) and (x + y + z) % e == 0
    ]
    D = [[act(I[h], r[i : i + 3]) for h in range(48)] for i in (0, 3, 6)]
    n = 0
    rows = []
    labels = {}
    force = []
    for q in pts:
        row = []
        for i in range(3):
            V = []
            for h in range(48):
                p = lin(q, D[i][h], -1)
                if (p, h) not in labels:
                    take = all(ok(lin(p, D[j][h]), j, h) for j in range(3))
                    n += take
                    labels[p, h] = n if take else 0
                v = labels[p, h]
                if q == zero and a and i == (0 if a == 4 else 2) and v:
                    force.append([v])
                V.append(v)
            row.append(V)
        rows.append(row)
    assert not a or corner or len(force) == 8
    return rows, (n, force)


class Model:
    def __init__(self, R, n, clauses):
        self.n = n
        self.cs = clauses
        self.k = len(R)
        self.T = self.next()
        self.cs.append([self.T])
        self.upper = []
        for i, j in combinations((0, 3, 6), 2):
            for g in product((1, -1), repeat=3):
                self.upper.append(
                    tuple(
                        sum((r[i + l] - r[j + l]) * g[l] for l in range(3)) for r in R
                    )
                )
        self.A = {}
        self.B = {}
        self.memo = {}

    def next(self):
        self.n += 1
        return self.n

    def front(self, f):
        if max(f) <= 0:
            return self.T
        if min(f) >= 0:
            return -self.T
        z = gcd(*f)
        f = tuple(a // z for a in f)
        if f not in self.A:
            self.A[f] = self.next()
        return self.A[f]

    def rear(self, f):
        if any(all(x <= y for x, y in zip(f, u)) for u in self.upper):
            return self.T
        if f not in self.B:
            self.B[f] = self.next()
        return self.B[f]

    def value(self, V):
        key = tuple(sorted(set(V) - {self.T}))
        if not key:
            return self.T
        if -self.T in key:
            return -self.T
        if len(key) == 1:
            return key[0]
        if key not in self.memo:
            v = self.next()
            self.memo[key] = v
            self.cs.extend([[-v, x] for x in key])
            self.cs.append([v] + [-x for x in key])
        return self.memo[key]

    def finish(self):
        if self.k == 2:
            for f, x in self.B.items():
                for g, y in self.B.items():
                    if x == y:
                        continue
                    c = self.front(lin(f, g, -1))
                    if c != -self.T:
                        self.cs.append([-c, -y, x])

            def order(a, b):
                return -F(a, b), b > 0

            K = sorted(
                ((order(a, b), x if b < 0 else -x) for (a, b), x in self.A.items())
            )
            for (_, x), (_, y) in zip(K, K[1:]):
                self.cs.append([x, -y])


def enrich(rows, P, form, R, external):
    M = Model(R, *form)

    @cache
    def inside(q):
        V = []
        for f in zip(*(wall(q[j : j + 3]) for j in range(0, len(q), 3))):
            V.append(M.front(f))
            V.append(M.rear(tuple(-x for x in f)))
        return M.value(V)

    pts = set(P)
    ds = {}
    for i in range(3):
        for h in range(48):

            def off(j):
                return tuple(
                    x
                    for r in R
                    for x in act(
                        I[h], lin(r[3 * j : 3 * j + 3], r[3 * i : 3 * i + 3], -1)
                    )
                )

            ds[i, h] = [off(j) for j in range(3) if i != j]
    for q, row in zip(P, rows):
        absent = row[3][0]
        if absent:
            v = inside(q)
            M.cs.extend([[absent, v], [-absent, -v]])
        if external:
            for i, L in enumerate(row[:3]):
                for h, x in enumerate(L):
                    if x:
                        for d in ds[i, h]:
                            u = lin(q, d)
                            if u in pts:
                                continue
                            v = inside(u)
                            if v != M.T:
                                M.cs.append([-x, v])
    M.finish()
    inside.cache_clear()
    return M.n, M.cs


def verify_low(exe, L):
    for name, a, W, R in L:
        if len(R) > 2:
            continue
        for backend in ("cadical195", "glucose4"):
            todo = W
            if len(R) == 1:
                rows, form = grid(R[0], a, 4)
                todo = [
                    w for w in todo if test(rows, w, backend, 20000, form) is not False
                ]
                print(name, backend, "grid", len(W), len(todo), flush=True)
            else:
                for d, c, cap in [(4, 167, 3000), (5, 180, 18000), (5, 189, 25000)]:
                    if not todo:
                        break
                    rows, P, form = build(exe, a, R, d, c)
                    form = enrich(rows, P, form, R, True)
                    before = len(todo)
                    todo = [
                        w
                        for w in todo
                        if test(rows, w, backend, cap, form) is not False
                    ]
                    print(name, backend, d, c, len(rows), before, len(todo), flush=True)
            assert not todo, (name, todo)
