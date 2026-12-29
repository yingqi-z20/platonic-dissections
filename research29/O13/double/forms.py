"""Real parameters when both the six group and the three group cover the corner."""

from collections import defaultdict
from itertools import combinations, product
from math import gcd
from pathlib import Path
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "certificate"))
from geometry import G, I, P, bits, closure, ev, left, lin, right, scale, tables, zero


def apply(h, x):
    """Apply h inverse."""
    return tuple((1 if s > 0 else -1) * x[abs(s) - 1] for s in G[h])


def div643(ac):
    for A, B, C in tables((6, 4, 3)):
        R = {ev(g, 1) for g in A}
        if ac == 4:
            if len(R) == 6:
                yield A, B, C
        elif len(R) == 3 and R.isdisjoint({ev(g, ac) for g in C}):
            yield A, B, C


def normray(v):
    g = gcd(*v)
    assert g
    return tuple(x // g for x in v)


def support(A):
    """Positive circuits of a matrix with two rows and entries 0,1,-1."""

    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    for i, a in enumerate(A):
        if not any(a):
            yield [(i, 1)]
        for j, b in enumerate(A[:i]):
            if any(a) and lin(a, b) == (0, 0):
                yield [(i, 1), (j, 1)]
            for k, c in enumerate(A[:j]):
                f = (det(b, c), det(c, a), det(a, b))
                if min(f) > 0 or max(f) < 0:
                    yield list(zip((i, j, k), map(abs, f)))


def regions(A, convert):
    pos = list(support(A))
    if {i for T in pos for i, w in T} != set(range(len(A))):
        return

    def ray(T):
        levels = [sum(w for j, w in T if j < k) for k in range(len(A) + 1)]
        return normray(sum(convert(levels), ()))

    Z = tuple(ray(T) for T in pos)
    for R in (Z, Z + (ray([(-1, 1)]),)):
        if R and all(
            any(r[i : i + 3] != r[j : j + 3] for r in R)
            for i, j in combinations((0, 3, 6), 2)
        ):
            yield R


def merge(p=0, q=0):
    """All weak orders of two sorted four-tuples."""
    if p == 4 and q == 4:
        yield ()
        return
    for i, j in product(range(5 - p), range(5 - q)):
        if i or j:
            for T in merge(p + i, q + j):
                yield ((i, j),) + T


def wall(u):
    return tuple(u[0] + a * u[1] + b * u[2] for a, b in product((-1, 1), repeat=2))


def opposite():
    K = [h for h in range(48) if ev(h, 1) == 1]
    sample = (30, 6, 2)
    J = [tuple(wall(sample).index(x) for x in wall(apply(h, sample))) for h in K]
    assert len(set(J)) == 8

    def permut(x, j):
        return tuple(x[i] for i in j)

    for T in merge():
        x = sum(((k,) * i for k, (i, j) in enumerate(T)), ())
        y = sum(((k,) * j for k, (i, j) in enumerate(T)), ())

        def e(x, k):
            return (x[0] > k) + (x[3] > k) - (x[1] > k) - (x[2] > k)

        A = [(e(x, k), e(y, k)) for k in range(len(T) - 1)]
        if {i for U in support(A) for i, w in U} != set(range(len(A))):
            continue
        Jx = [j for j in J if permut(x, j) == x]
        for w in sorted({permut(y, j) for j in J}):
            if min(permut(w, j) for j in Jx) != w:
                continue

            def convert(levels):
                def vec(z):
                    a, b, c, d = [levels[j] for j in z]
                    assert a + d == b + c
                    return (a + d, c - a, b - a)

                return vec(x), zero, scale(vec(w), -1)

            yield from regions(A, convert)


def orders(n):
    if n == 0:
        yield ()
        return
    for p in orders(n - 1):
        for j in range(max(p, default=-1) + 1):
            yield p + (j,)
        for j in range(max(p, default=-1) + 2):
            yield tuple(t + (t >= j) for t in p) + (j,)


def adjacent():
    for X in orders(6):
        if not all(a <= b for a, b in zip(X[::2], X[1::2])):
            continue
        A = []
        for j in range(max(X)):
            a, b, c = [int(x <= j < y) for x, y in zip(X[::2], X[1::2])]
            A.append((a - b, b - c))

        def convert(levels):
            P = [levels[j] for j in X]
            x, y, z = [a + b for a, b in zip(P[::2], P[1::2])]
            c = 2 * (P[1] - P[0])
            assert c >= 0 and all(2 * (b - a) == c for a, b in zip(P[::2], P[1::2]))
            return (x + y, y - x, c), zero, (y - z, y + z, c)

        yield from regions(A, convert)


def partition(A, B, C):
    b = B[0]
    D = left(I[b], B)
    L = right(C, I[C[0]])
    assert set(L) <= set(A)
    H = closure(D + left(I[b], right(L, b)))
    return tuple(sorted({bits(right(D, g)) for g in H}))


def allowed(rays, ac):
    graph = []
    for j in [0, 6]:
        axis = 1 if j == 0 else ac

        # Coordinates taken at the source of the label sent to B.
        def margins(r, l, k):
            u = lin(apply(l, r[k : k + 3]), r[j : j + 3], -1)
            if axis == -1:
                u = scale(u, -1)
            if axis == 2:
                u = u[1], u[0], u[2]
            return wall(u)

        def can(l):
            for k in (0, 6):
                for f in zip(*(margins(r, l, k) for r in rays)):
                    if min(f) >= 0 and max(f) > 0:
                        return False
            return True

        graph.append(bits(l for l in range(48) if can(l)))
    return graph


def jobs(ac):
    parts = defaultdict(list)
    for S in div643(ac):
        parts[partition(*S)].append(tuple(map(bits, S)))
    assert sum(map(len, parts.values())) == 1984
    assert len(parts) == 43
    cases = []
    shapes = adjacent() if ac == 2 else opposite()
    count = 0
    for R in shapes:
        count += 1
        v, w = allowed(R, ac)
        W = [s for p, J in parts.items() if all(v & b and w & b for b in p) for s in J]
        if W:
            assert 1 <= len(R) <= 6
            cases.append((("a" if ac == 2 else "o") + str(len(cases)), ac, W, R))
    print("shapes", count, "of which B-feasible", len(cases), flush=True)
    return cases
