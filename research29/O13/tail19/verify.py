"""Search simultaneous singularity conditions for the 2+1 tail."""

from itertools import permutations

G = [
    tuple(-x if j >> b & 1 else x for b, x in enumerate(p))
    for p in permutations((1, 2, 3))
    for j in range(8)
]


def ev(g, s):
    return G[g][s - 1] if s > 0 else -G[g][-1 - s]


P = [[G.index(tuple(ev(g, s) for s in h)) for h in G] for g in range(48)]
I = [r.index(0) for r in P]
from collections import Counter

from math import gcd

from fractions import Fraction as Q


def act(h, v):
    t = [0] * 3
    for i, a in enumerate(G[h]):
        t[abs(a) - 1] = v[i] if a > 0 else -v[i]
    return tuple(t)


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def special(v):
    return sorted(set(act(h, v) for h in range(48)))


def conj(x, h):
    return P[P[x][h]][I[x]]


D = [special(u) for u in [(1, 1, 1), (1, 0, 0), (1, 1, 0)]]


def canonical(h, g):
    return min(
        (conj(x, a), conj(x, b))
        for x in range(48)
        for a, b in ((h, g), (I[h], P[I[h]][g]))
    )


def matrix(i, h, g, d=(0, 0, 0)):
    U = D[i]
    m = [[Q() for _ in U] for _ in U]
    for j, x in enumerate(U):
        m[j][j] += 1
        m[U.index(act(h, x))][j] += 1
        m[U.index(act(g, x))][j] += Q(2) ** dot(d, x)
    return m


def test(m):
    t = [r + [Q(1)] for r in m]
    u = 0
    for j in range(len(m)):
        for k in range(u, len(m)):
            if t[k][j]:
                break
        else:
            continue
        t[k], t[u] = t[u], t[k]
        t[u] = [x / t[u][j] for x in t[u]]
        for r in range(len(m)):
            if r != u and t[r][j]:
                t[r] = [x - t[r][j] * y for x, y in zip(t[r], t[u])]
        u += 1
    return u < len(m) and all(
        (min(row[:-1]) < 0 or row[-1] > 0 or max(row) == 0 and row[-1] == 0)
        and (max(row[:-1]) > 0 or row[-1] < 0 or min(row) == 0 and row[-1] == 0)
        for row in t
    )


def pairlist():
    return sorted(
        {canonical(h, g) for h in range(1, 48) if h == I[h] for g in range(48)}
    )


def polynomial(i, h, g, col=-1):
    U = D[i]
    o = (0, 0, 0)
    out = Counter({(0, o): 1})
    for j, x in enumerate(U):
        rows = (
            [(a, o) for a in range(len(U))]
            if j == col
            else [(j, o), (U.index(act(h, x)), o), (U.index(act(g, x)), x)]
        )
        step = Counter()
        for (mask, y), c in out.items():
            if not c:
                continue
            for r, v in rows:
                if mask >> r & 1:
                    continue
                e = tuple(a + b for a, b in zip(y, v))
                step[mask | 1 << r, e] += -c if (mask >> r).bit_count() % 2 else c
        out = step
    return {e: c for (s, e), c in out.items() if c}


def unit(v):
    t = gcd(*v)
    if not t:
        return v
    if v < (0, 0, 0):
        t = -t
    return tuple(a // t for a in v)


def orth(u, v):
    return unit(tuple(u[i - 2] * v[i - 1] - v[i - 2] * u[i - 1] for i in range(3)))


def combine(poly, B, m=0):
    c = Counter()
    for e, a in poly.items():
        c[tuple(dot(e, b) for b in B)] += a
    return {e: (a % m if m else a) for e, a in c.items() if (a % m if m else a)}


def split(B, c, m):
    u = min(c, key=lambda x: sum(not m and c[y] * c[x] < 0 or m and y != x for y in c))
    seen = set()
    for v in c:
        if u == v or (not m and c[u] * c[v] > 0):
            continue
        z = unit(tuple(a - b for a, b in zip(u, v)))
        if z in seen:
            continue
        seen.add(z)
        k = next(i for i, x in enumerate(z) if x)
        T = [
            unit(tuple(z[k] * a - z[j] * b for a, b in zip(w, B[k])))
            for j, w in enumerate(B)
            if j != k
        ]
        if T:
            yield tuple(T)


def key(B):
    return orth(*B) if len(B) == 2 else B[0] if len(B) == 1 else (0, 0, 0)


def planes(polys):
    T = [((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    for p, m in polys:
        keep = {}
        for B in T:
            c = combine(p, B, m)
            if not c:
                keep[len(B), key(B)] = B
                continue
            for W in split(B, c, m):
                if not combine(p, W, m):
                    keep[len(W), key(W)] = W
                elif len(W) == 2:
                    for W2 in split(W, combine(p, W, m), m):
                        if not combine(p, W2, m):
                            keep[len(W2), key(W2)] = W2
        T = list(keep.values())
        if not T:
            break
    return T


def rank(matrix):
    t = [row.copy() for row in matrix]
    k = 0
    for j in range(len(t[0])):
        q = next((v for v in range(k, len(t)) if t[v][j]), None)
        if q is None:
            continue
        t[k], t[q] = t[q], t[k]
        for i in range(k + 1, len(t)):
            c = t[i][j] / t[k][j]
            t[i] = [x - c * y for x, y in zip(t[i], t[k])]
        k += 1
    return k


def run():
    assert len(G) == 48 and (len(D[0]), len(D[1])) == (8, 6)
    ps = pairlist()
    print("classes", len(ps))
    assert len(ps) == 45
    hits = set()
    for h, g in ps:
        if not test(matrix(0, h, g)):
            continue
        L = [(polynomial(0, h, g, j), 0) for j in range(-1, 8)]
        S = planes(L)
        assert all(len(B) == 1 for B in S)
        A = sorted({B[0] for B in S})
        B = [v for v in A if test(matrix(0, h, g, v))]
        C = [v for v in B if not combine(polynomial(1, h, g), [v], 4)]
        print(G[h], G[g], len(A), len(B), len(C), A)
        for d in C:
            hits.add((G[h], G[g], d))
    h = G.index((-1, 3, 2))
    g = G.index((2, 1, 3))
    assert hits == {(G[h], G[g], d) for d in ((1, 0, 1), (0, 1, 1))}
    for u, v, d in sorted(hits):
        U = D[1]
        assert U == [
            (-1, 0, 0),
            (0, -1, 0),
            (0, 0, -1),
            (0, 0, 1),
            (0, 1, 0),
            (1, 0, 0),
        ]
        M = matrix(1, h, g, d)
        assert rank(M) == 5
        assert all(
            rank([r + [Q(bool(y[i]))] for y, r in zip(U, M)]) == 6 for i in range(3)
        )
        # Multiply kernel polynomials by X to avoid negative degrees.
        for x in range(1, 7):
            f = (
                [x, -x - 1, x, 1, -x - 1, 1]
                if d[0]
                else [x, -x * (x + 1), x * x, Q(1, x), -Q(x + 1, x), 1]
            )
            for z in U:
                s = sum(
                    t
                    * (
                        int(y == z)
                        + int(act(h, y) == z)
                        + int(act(g, y) == z) * Q(x) ** dot(y, d)
                    )
                    for y, t in zip(U, f)
                )
                assert s == 0
        print(d, "rank and kernel OK")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    run()
