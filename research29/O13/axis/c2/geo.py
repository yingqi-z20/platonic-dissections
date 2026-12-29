"""Exact Farkas verification over Q(sqrt(3 M))."""

from itertools import product
from math import gcd, isqrt
from functools import cache
from angle import motions, shape


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def times(z, n):
    return (z[0] * n, z[1] * n)


def sign(x, r):
    a, b = x
    if a < 0:
        return -sign((-a, -b), r)
    if b >= 0:
        return int(a + b > 0)
    return 1 if a * a > r * b * b else -1 if a * a < r * b * b else 0


def mul(x, y, r):
    a, b = x
    c, d = y
    return a * c + r * b * d, a * d + b * c


def verify_ray(rows, idx, r):
    # Each chosen row is an upper bound. Eliminate the coefficients of all variables.
    assert idx and len(idx) == len(set(idx)) and all(0 <= i < len(rows) for i in idx)
    P = {}
    for num, i in enumerate(idx):
        g = rows[i].copy()
        g[25 + num] = (1, 0)
        while True:
            h = min(g)
            if h >= 24:
                if 24 not in g:
                    return False
                return all(
                    sign(x, r) * sign(g[24], r) < 0 for k, x in g.items() if k > 24
                )
            if h not in P:
                P[h] = g
                break
            B = P[h]
            C = {}
            for j in g.keys() | B.keys():
                x = add(
                    mul(g.get(j, (0, 0)), B[h], r),
                    mul(B.get(j, (0, 0)), times(g[h], -1), r),
                )
                if x != (0, 0):
                    C[j] = x
            d = gcd(*(v for x in C.values() for v in x))
            g = {j: (a // d, b // d) for j, (a, b) in C.items()}
    return False


def rot(s, c):
    a = (2, 1, -1, -2, -1, 1)[c]
    b = (0, 1, 1, 0, -1, -1)[c]
    return (a, b, -3 * s * b, s * a)


def rel(P, Q):
    a, b, c, d = P
    w, x, y, z = Q
    det = (w * z - x * y) // 4
    assert abs(det) == 1
    M = (a * z - b * y, -a * x + b * w, c * z - d * y, -c * x + d * w)
    assert not any(x % 2 for x in M)
    return tuple(x // (2 * det) for x in M)


def facet(normal, u, v):
    a, b, c = normal
    return 3 * (a * v - b * u), c, 3 * (a * u + b * v)


def pull(N, P):
    x, y, _ = N
    a, b, c, d = P
    return ((x * a, y * c), (x * b, y * d))


def inner(N, V, r):
    return add(mul(N[0], V[0], r), mul(N[1], V[1], r))


def put(g, j, t):
    g[j] = add(g.get(j, (0, 0)), t)
    if g[j] == (0, 0):
        del g[j]


def point(k, u, v):
    s = (-1) ** (k % 2)
    return (s * v, (-s * u, 0), (0, 0)) if k < 2 else (0, (0, 0), (0, s))


def scenarios(f, g):
    for num, (i, k, a, m, L) in enumerate(motions(f, g)):
        E = shape(a, L)
        phases = set(c for h, e, s, c in E)
        assert {0, 2, 4} <= phases or any((r + 3) % 6 in phases for r in phases)
        t = min(h for h, e, s, c in E if c % 3)
        assert 1 <= t <= 3
        for G in (13, 26):
            if G % k:
                continue
            for d in range(1, 25):
                for v in range(1, 26):
                    u = v + d
                    if gcd(d, v) != 1 or d * v * G > 12 * (2 * v + d):
                        continue
                    if 3 * (u + v) ** 2 * u * u > 4 * d * d * (2 * t + 1) ** 2 * (
                        u * u + v * v
                    ):
                        continue
                    yield (num, u, v, G), E


def build(u, v, G, E):
    M = u * u + v * v
    r = 3 * M
    assert isqrt(r) ** 2 != r
    F = [facet(N, u, v) for N in product((1, -1), repeat=3)]
    C = [rot(s, c) for t, e, s, c in E]
    I = rot(1, 0)
    A = ((G * v, 0), (0, 0))

    def move(g, j, q, factor):
        if j < 2:
            put(g, 24, times(inner(q, A, r), -factor))
        else:
            assert 2 <= j <= 13
            put(g, 2 * j - 4, times(q[0], factor))
            put(g, 2 * j - 3, times(q[1], factor))

    def start():
        S = []
        for i, (t, e, s, c) in enumerate(E):
            for N in F:
                n = N[2]
                # Images of A and the four corners of its cap. Only the smallest RHS matters.
                base = (2 * (3 * M * G - n * (G * u - 2 * t)), 0)
                f = 1
                limit = base
                for k in range(4):
                    z, x, y = point(k, u, v)
                    d = u - z
                    q = (add(x, (-v, 0)), y)
                    rhs = add(
                        times(add(base, (4 * n, 0)), d),
                        times(inner(pull(N, C[i]), q, r), -2),
                    )
                    if sign(add(times(rhs, f), times(limit, -d)), r) < 0:
                        f = d
                        limit = rhs
                g = {}
                put(g, 24, limit)
                move(g, i, pull(N, I), f)
                if g:
                    S.append(g)
                # The common other endpoint of the prototype.
                g = {}
                put(g, 24, (2 * (3 * M * G - n * (-G * u + 24 - 2 * t)), 0))
                move(g, i, pull(N, I), 1)
                move(g, 13, pull(N, C[i]), 1)
                if g:
                    S.append(g)
        return S

    @cache
    def target(k, j):
        S = []
        h, e, s, c = E[j]
        z, x, y = point(k, u, v)
        z *= e
        for i, (t, _, _, _) in enumerate(E):
            Q = rel(C[i], C[j])
            for N in F:
                n = N[2]
                g = {}
                put(g, 24, (2 * (3 * M * G - n * (G * z + 2 * h - 2 * t)), 0))
                put(g, 24, times(inner(pull(N, Q), (x, y), r), -e * G))
                move(g, i, pull(N, I), 1)
                move(g, j, pull(N, Q), -1)
                if g:
                    S.append(g)
        return S

    return start(), target, r


ORDER = [2, 3, 0, 1]


def check_tree(R, target, r, T, d=0):
    if isinstance(T[0], int):
        assert verify_ray(R, T, r)
        return 1, len(T)
    assert len(T) == 13 and d < 4
    counts = [
        check_tree(R + target(ORDER[d], i), target, r, W, d + 1)
        for i, W in enumerate(T)
    ]
    return sum(n for n, m in counts), max(m for n, m in counts)


def verify(f, g, path):
    import json

    data = json.load(open(path))
    n = m = cases = 0
    for (num, u, v, G), E in scenarios(f, g):
        T = data.pop(str((num, u, v, G)))
        a, b = check_tree(*build(u, v, G, E), T)
        n += a
        m = max(m, b)
        cases += 1
    assert not data
    print("geometry cases, Farkas leaves, max rows", cases, n, m, flush=True)
