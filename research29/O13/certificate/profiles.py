"""Arithmetic sieve at a corner. All internal calculations use integers."""

from math import gcd
from itertools import combinations, product
from functools import lru_cache
from sys import argv


@lru_cache(None)
def degrees(n):
    a, b, c = n
    return [
        (x, y, (48 - a * x - b * y) // c)
        for x in range(48 // a + 1)
        for y in range((48 - a * x) // b + 1)
        if (48 - a * x - b * y) % c == 0
    ]


def mean(n):
    # Projection to first two coordinates, supporting line through the centroid.
    P = [(x * sum(n) - 48, y * sum(n) - 48) for x, y, z in degrees(n)]
    if (0, 0) in P:
        return True
    if not P:
        return False
    for a, b in P:
        if all(a * y >= b * x for x, y in P) and all(
            a * y != b * x or a * x + b * y > 0 for x, y in P
        ):
            return False
    return True


def partitions(k):
    for a in range(1, k):
        for b in range(1, a + 1):
            c = k - a - b
            if 1 <= c <= b and mean((a, b, c)):
                yield a, b, c


def allocations(s, num):
    if not num:
        if not s:
            yield ()
    else:
        for i in range(min(8, s) + 1):
            for tail in allocations(s - i, num - 1):
                yield (i,) + tail


@lru_cache(None)
def axis_feasible(n, x):
    # One bucket for each of six output axes, terms are contributions per placement.
    if any(xi > 8 for xi in x):
        return False
    terms = tuple(sorted(w for m, w in zip(n, x) for _ in range(m) if w))
    return pack(terms)


@lru_cache(None)
def pack(terms):
    if not terms:
        return True
    for r in product(
        *(range(min(terms.count(w), 8 // w) + 1) for w in sorted(set(terms)))
    ):
        remaining = list(terms)
        if not r[-1]:
            continue
        if sum(w * m for w, m in zip(sorted(set(terms)), r)) != 8:
            continue
        if any(c > terms.count(w) for w, c in zip(sorted(set(terms)), r)):
            continue
        for w, c in zip(sorted(set(terms)), r):
            for _ in range(c):
                remaining.remove(w)
        if pack(tuple(remaining)):
            return True
    return False


def possible(n):
    p = degrees(n)
    rigid = [x for x in p if max(x) <= 8 and axis_feasible(n, x)]
    line = [x for x in p if min(x) == 0 and max(x) <= 16]
    return rigid, line


if __name__ == "__main__":
    for k in map(int, argv[1:] or [13, 17, 19]):
        print("k =", k, "ordinary / edge-collinear")
        for n in partitions(k):
            print(n, *possible(n))
