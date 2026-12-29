"""Additive consequences of equality in the complex triangle inequality."""

from gaps import *
from collections import Counter
from math import gcd


class Lattice:
    def __init__(self, d):
        self.d = d
        self.U = {}

    def reduce(self, z):
        w = list(z)
        for j in sorted(self.U):
            d = self.U[j]
            a = w[j] // d[j]
            if a:
                w = list(add(w, d, 1, -a))
        return tuple(w)

    def put(self, z):
        z = self.reduce(z)
        if not any(z):
            return False
        j = next(j for j, x in enumerate(z) if x)
        if z[j] < 0:
            z = tuple(-x for x in z)
        old = self.U.get(j)
        self.U[j] = z
        if old:
            self.put(old)
        return True

    def size(self):
        if len(self.U) != self.d:
            return 0
        from math import prod

        return prod(z[j] for j, z in self.U.items())


def rows(U, T):
    m, b, _ = T[1]
    L = T[2]
    d = len(U) + 1 + len(L) - m - 1
    A = [(1,) + key(U, 0, i) + (0,) * (d - 1 - len(U)) for i in range(m)]
    A.extend(tuple(int(j == i) for j in range(d)) for i in range(1 + len(U), d))
    A.append((0,) * d)
    return A


def equations(T, A):
    M = [Counter() for j in range(7)]
    L = T[2]
    for i, (x, p, q) in enumerate(L):
        for j, (y, r, s) in enumerate(L[:i]):
            d = (x - y) % 13
            v = add(A[i], A[j], 1, -1)
            if d > 6:
                v = tuple(-x for x in v)
                d = 13 - d
            if p * r - q * s:
                M[d][v] += p * r - q * s
    return M


def order(U, T):
    A = rows(U, T)
    n = len(A[0])
    H = Lattice(n)
    M = equations(T, A)
    assert all(c < 0 for c in M[0].values())
    # C_j minus C_0 =0 means all frequencies in E_j sum to their total (r-2 sum M_0)
    E = M[1:]
    for P in E:
        for u, c in M[0].items():
            P[u] -= c
            P[tuple(-x for x in u)] -= c
        P[(0,) * n] -= sum(P.values())
    change = True
    while change:
        change = False
        for P in E:
            f = Counter()
            for k, c in P.items():
                f[H.reduce(k)] += c
            f = {k: c for k, c in f.items() if c}
            if not f:
                continue
            assert sum(f.values()) == 0
            if max(map(abs, f.values())) * 2 == sum(map(abs, f.values())):
                v = next(iter(f))
                for u in f:
                    change |= H.put(add(u, v, 1, -1))
    return H, E
