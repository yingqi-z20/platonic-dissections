"""Necessary Laurent minor identities tested by rational row elimination."""

from gaps import add
from collections import Counter
from fractions import Fraction
from itertools import product


def supports(a):
    def ranks(i, u):
        if i == 0 or i == len(a) - 1:
            return [3]
        return [1, 2] if u == 1 else [1, 2, 3]

    for R in product(*(ranks(i, u) for i, u in enumerate(a))):
        yield R


def unit(a, R):
    assert a[0] in (2, 3) and a[-1] in (2, 3)
    n = len(a)
    return [
        (
            t
            if not t == 3 and x == 1
            else 3
            if t == 3 and (x == 2 or i in (0, n - 1) and x == 3)
            else 0
        )
        for i, (x, t) in enumerate(zip(a, R))
    ]


def linforms(a, A, R):
    # Each coefficient is a Laurent monomial in formal units (one or two free variables per entry).
    n = len(A)
    U = unit(a, R)
    start = 0 if U[0] else n - 1 if U[-1] else None
    x = {}
    y = {}
    z = {}
    w = {}
    ix = 0

    def make(k):
        nonlocal ix
        ix += 1
        if k:
            return ix, -ix
        ix += 1
        return ix - 1, ix

    for i, g in enumerate(R):
        if g & 1:
            x[i], z[i] = (0, 0) if i == start else make(U[i] & 1)
        if g & 2:
            if i == start:
                y[i], w[i] = 0, 0
            elif start is not None and i in (0, n - 1):
                y[i], w[i] = x[i], z[i]
            else:
                y[i], w[i] = make(U[i] & 2)
    # rows 1=(x,y), 2=(w,z), 3=x*,y*; 4=w*,z*
    eq = {}
    for k, (r, s, l, m, rev) in enumerate(
        ((x, y, z, w, 1), (x, y, z, w, -1), (x, y, y, x, -1), (w, z, z, w, -1))
    ):
        for p, q, sig in [(r, l, 1), (s, m, -1)]:
            for i, u in p.items():
                for j, v in q.items():
                    e = add(A[i], A[j], 1, rev)
                    f = eq.setdefault((k, e), Counter())
                    d = [0] * ix
                    if u:
                        d[abs(u) - 1] += 1 if u > 0 else -1
                    if v:
                        d[abs(v) - 1] += 1 if v > 0 else -1
                    f[tuple(d)] += sig

    def bar(q):
        pairs = []
        for i, c in q.items():
            j = (z if q is x else x if q is z else w if q is y else y)[i]
            if c:
                pairs.append((c, j))
        return pairs

    swaps = bar(x) + bar(y)

    def conjugate(t):
        d = list(t)
        for i, j in swaps:
            if j == -i:
                d[i - 1] = -t[i - 1]
            else:
                d[i - 1], d[j - 1] = t[j - 1], t[i - 1]
        return tuple(d)

    P = list(eq.values())
    P += [Counter({conjugate(v): c for v, c in f.items()}) for f in eq.values()]
    return ix, P


def reduce(P):
    while True:
        piv = None
        best = None
        H = []
        for f in P:
            g = {u: v for u, v in f.items() if v}
            if not g:
                continue
            if len(g) == 1:
                return None
            H.append(g)
            if len(g) != 2:
                continue
            (u, v), (r, s) = tuple(g.items())
            d = add(u, r, 1, -1)
            for j, c in enumerate(d):
                if abs(c) == 1:
                    if c == -1:
                        d = tuple(-x for x in d)
                        v, s = s, v
                    score = sum(map(abs, d))
                    if best is None or score < best:
                        piv = (d, j, Fraction(-s, v))
                        best = score
                    break
        if piv is None:
            return H
        d, j, w = piv
        P = []
        for f in H:
            g = Counter()
            for u, c in f.items():
                e = u[j]
                v = add(u, d, 1, -e) if e else u
                g[v] += c * w**e if e else c
            P.append(g)


def reject(P, d=1):
    H = {}
    ids = sorted({j for f in P for u in f for j, x in enumerate(u) if x})
    T = [(0,) * len(next(iter(P[0])))]
    for j in ids:
        for v in list(T):
            for s in range(-d, d + 1):
                if s and sum(map(abs, v)) + abs(s) <= d:
                    T.append(v[:j] + (s,) + v[j + 1 :])
    for f in P:
        for u in set(add(x, v) for x in f for v in T):
            r = {add(v, u, 1, -1): c for v, c in f.items() if c}
            while r:
                j = max(r, key=lambda a: (sum(map(abs, a)), a))
                if not any(j):
                    return True
                if j not in H:
                    H[j] = r
                    break
                a = Fraction(r[j], H[j][j])
                for v, c in H[j].items():
                    b = r.get(v, 0) - a * c
                    if b:
                        r[v] = b
                    else:
                        r.pop(v, None)
    return False


def test(a, A):
    counts = [0, 0]
    assert len(a) == len(A)
    for R in supports(a):
        counts[0] += 1
        n, P = linforms(a, A, R)
        E = reduce(P)
        if E is None:
            continue
        counts[1] += 1
        assert reject(E, 2), (a, A, R)
    return tuple(counts)
