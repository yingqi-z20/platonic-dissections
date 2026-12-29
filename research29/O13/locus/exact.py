"""An exact formulation by individual targets, without using the list of five slot patterns."""

from symbolic import Oracle, rays, zero, HERE
from center import info, face
from geometry import P, I, G, right
import json, sys, z3, math
from time import monotonic
from itertools import product
from functools import cache
import operator

A, B, C, H, n, b, c = info(7825)
S = A, B, C
U = sorted({right(H, h) for h in range(48)})
assert len(U) == 4


def plus(x, y):
    return tuple(map(operator.add, x, y))


def sub(x, y):
    return tuple(map(operator.sub, x, y))


def minus(x):
    return tuple(map(operator.neg, x))


def crosscoord(h, j):
    a = G[I[h]][j]
    return abs(a) - 1, 1 if a > 0 else -1


@cache
def offset(i, h):
    z = [0] * 18
    if i:
        for j in range(3):
            k, sign = crosscoord(h, j)
            z[k * 6 + (i - 1) * 3 + j] = sign
    return tuple(z)


@cache
def target(q, g):
    return tuple(
        (P[I[a]][g], plus(q, offset(i, P[I[a]][g]))) for i, T in enumerate(S) for a in T
    )


def height(f, y):
    return tuple(sum(w * v for w, v in zip(f, col)) for col in zip(*y))


def minify(v):
    g = math.gcd(*v)
    return tuple(x // g for x in v) if g else v


class Exact:
    groups = S
    outputs = U

    def __init__(self, b, k):
        i, Y, L = rays()[b][k]
        assert L == [7825]
        self.label = (i, b, k)
        self.s = z3.SolverFor("QF_LRA")
        self.basis = [tuple(-x for x in v[3:]) + (0,) for v in Y]
        self.basis.append((0,) * 6 + (1,))
        self.vars = z3.Reals(" ".join("r" + str(i) for i in range(len(self.basis))))
        self.values = {}
        self.s.add(*(z > 0 for z in self.vars[:-1]), self.vars[-1] >= 0)
        V = [
            tuple(sum(x * y for x, y in zip(face(j), r[:3])) for r in self.basis)
            for j in range(4)
        ]
        W = [
            tuple(sum(x * y for x, y in zip(face(j), r[3:6])) for r in self.basis)
            for j in range(4)
        ]
        assert min(W[2]) >= 0 and max(W[2]) > 0 and min(V[2]) >= 0 and max(V[2]) > 0
        assert (
            min(V[1]) >= 0
            and max(V[1]) > 0
            and min(sub(W[1], V[1])) >= 0
            and max(sub(W[1], V[1])) > 0
        )
        assert all(
            min(sub(W[j], V[j]) if j < 2 else sub(V[j], W[j])) >= 0 for j in range(4)
        )
        self.t = tuple(3 * x for x in W[1][:-1]) + (1,)
        D = (sub(W[0], V[0]), sub(plus(W[2], W[2]), V[2]))
        self.M = (W[0], W[1], plus(W[2], W[2]), plus(V[3], D[b]))
        self.cache = {}
        self.measure = {}
        self.rows = set()
        for y in [D[b], sub(D[1 - b], D[b]), sub(V[3], D[b])]:
            self.s.add(self.nonpos(minus(y)))

    def nonpos(self, y):
        if max(y) <= 0:
            return True
        if min(y) >= 0 and max(y[:-1]) > 0:
            return False
        y = minify(y)
        if y not in self.cache:
            self.cache[y] = sum(x * v for x, v in zip(y, self.vars) if x) <= 0
        return self.cache[y]

    def positive(self, y):
        z = self.nonpos(y)
        return not z if type(z) == bool else z3.Not(z)

    def at(self, q):
        if q not in self.measure:
            self.measure[q] = tuple(
                tuple(
                    sum(a * c for a, c in zip(q[6 * j : 6 * j + 6], r))
                    for r in self.basis
                )
                for j in range(3)
            )
        return self.measure[q]

    def var(self, h, q):
        if q == zero:
            return G[h][0] == 1
        key = h, q
        if key in self.values:
            return self.values[key]
        t = self.at(q)
        y = tuple(
            t[j] if w > 0 else minus(t[j])
            for j, w in (crosscoord(h, x) for x in range(3))
        )
        need = []
        for j in range(4):
            f = face(j)
            v = height(f, y)
            s = G[h][0]
            if f[abs(s) - 1] * s > 0:
                terms = (self.nonpos(v), self.positive(sub(plus(self.t, v), self.M[j])))
            else:
                terms = (self.nonpos(sub(self.M[j], v)), self.positive(sub(self.t, v)))
            for u in terms:
                if u is False:
                    self.values[key] = False
                    return False
                if u is not True:
                    need.append(u)
        x = z3.Bool("x" + str(len(self.values)))
        if need:
            self.s.add(z3.Implies(x, z3.And(need)))
        self.values[key] = x
        return x

    def position(self, row):
        if row in self.rows:
            return
        self.rows.add(row)
        r, q = row[0], tuple(row[1:])
        assert len(q) == 18 and r in range(4)
        required = []
        for j in range(4):
            h = height(face(j), self.at(q))
            required += [self.nonpos(h), self.positive(plus(self.t, h))]
        live = z3.And(*[x for x in required if x is not True])
        for g in self.outputs[r]:
            pool = []
            for i, L in enumerate(self.groups):
                for a in L:
                    h = P[I[a]][g]
                    x = self.var(h, plus(q, offset(i, h)))
                    if x is not False:
                        pool.append(x)
            self.s.add(z3.Or(pool) == live)
            if len(pool) > 1:
                self.s.add(z3.AtMost(*pool, 1))

    def witness(self, timeout=60000):
        self.s.set(timeout=timeout)
        status = self.s.check()
        if status == z3.unsat:
            return None
        if status != z3.sat:
            raise ValueError(status)
        m = self.s.model()
        W = [m.eval(x).as_fraction() for x in self.vars]
        D = math.lcm(*(x.denominator for x in W))
        v = tuple(int(x * D) for x in W)
        return minify(
            tuple(sum(a * r[j] for a, r in zip(v, self.basis)) for j in range(6))
            + (sum(a * x for a, x in zip(v, self.t)),)
        )


def seeds(b, k):
    p = HERE / f"trial{b}-{k}.json"
    return sorted({tuple(r) for v, W in json.loads(p.read_text()) for r in W})


def filename(b, k):
    return HERE / f"cloud{b}-{k}.json"


def loadrows(b, k):
    p = filename(b, k)
    return list(map(tuple, json.loads(p.read_text()))) if p.exists() else seeds(b, k)


def solve(b, k, steps=100, limit=125000):
    t = monotonic()
    F = Exact(b, k)
    W = loadrows(b, k)
    oracle = Oracle(limit, "sparse")
    solved = False
    try:
        for m in range(steps):
            for pos in W:
                F.position(pos)
            filename(b, k).write_text(json.dumps(sorted(F.rows), separators=(",", ":")))
            v = F.witness()
            print(
                F.label,
                m,
                len(F.rows),
                len(F.cache),
                len(F.values),
                round(monotonic() - t, 2),
                v,
                flush=True,
            )
            if v is None:
                solved = True
                break
            W, k0 = oracle.ask(F.label, v)
            if not set(W) - F.rows:
                print("insufficient", F.label, k0, len(W), flush=True)
                break
    finally:
        oracle.close()
    return solved


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    for key in sys.argv[1:] or [
        "0-0",
        "0-1",
        "0-4",
        "0-7",
        "0-9",
        "0-11",
        "1-0",
        "0-2",
        "0-3",
        "0-5",
        "0-6",
        "0-8",
        "0-10",
        "0-12",
    ]:
        b, k = map(int, key.split("-"))
        print("complete", key, solve(b, k), flush=True)
