"""Exact finite test for two-parameter direction matrices."""

from prepare import *
from math import gcd
from functools import cache


def parse(stream):
    for s in stream:
        n, a, d, m = s.split()
        assert m == "1"
        T = [tuple(map(int, next(stream).split())) for _ in range(int(d))]
        k, *r = map(int, next(stream).split())
        assert len(r) == 9 * k
        yield n, int(a), T, [tuple(r[j * 9 : j * 9 + 9]) for j in range(k)]


def write(f, data):
    for n, a, T, R in data:
        if T:
            print(n, a, len(T), 1, file=f)
            for S in T:
                print(*S, file=f)
            print(len(R), *sum(R, ()), file=f)


def apply(h, y):
    v = [0] * 3
    for a, b in zip(G[h], y):
        v[abs(a) - 1] = b if a > 0 else -b
    return tuple(v)


@cache
def counts(S, U):
    V = []
    for s in S:
        Q = []
        for y in U:
            v = [0] * len(U)
            for h in range(48):
                if s >> h & 1:
                    v[U.index(apply(h, y))] += 1
            Q.append(tuple(x - v[-1] for x in v[:-1]))
        V.append(Q)
    return V


def product3(r, i, y):
    return sum(v * z for v, z in zip(r[3 * i : 3 * i + 3], y))


def singular(U, S, R, params, prime=1009, x=3):
    T = counts(S, U)
    rows = {}
    for j, y in enumerate(U):
        W = [
            pow(x, sum(product3(r, i, y) * t for r, t in zip(R, params)), prime)
            for i in range(3)
        ]
        v = [sum(w * Q[j][k] for w, Q in zip(W, T)) % prime for k in range(len(U) - 1)]
        for k in range(len(v)):
            if v[k]:
                if k in rows:
                    v = [(a - v[k] * b) % prime for a, b in zip(v, rows[k])]
                else:
                    c = pow(v[k], -1, prime)
                    rows[k] = [(z * c) % prime for z in v]
                    break
        if len(rows) + 1 == len(U):
            return False
    return True


def faces(z):
    return tuple(sorted({apply(h, z) for h in range(48)}))


directions = [faces(z) for z in ((1, 0, 0), (1, 1, 1), (1, 1, 0))]


def evaluate(S, R):
    if len(R) == 1:
        return None if all(singular(U, S, R, [1]) for U in directions) else []
    assert len(R) == 2
    for U in directions:

        def span(r):
            z = 0
            for y in U:
                f = [product3(r, i, y) for i in range(3)]
                z += max(f) - min(f)
            return z

        a, b = map(span, R)
        if singular(U, S, R, [b + 1, 1]):
            continue
        return [
            (i, j)
            for i in range(1, b + 1)
            for j in range(1, a + 1)
            if gcd(i, j) == 1 and all(singular(V, S, R, [i, j]) for V in directions)
        ]
    return None


if __name__ == "__main__":
    for n, a, T, R in parse(sys.stdin):
        for S in T:
            print(n, S, evaluate(S, R))
