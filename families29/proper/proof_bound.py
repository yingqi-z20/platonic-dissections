"""Exact union bounds and the list of cases that need the finite sign test."""

from collections import Counter
from functools import lru_cache
from itertools import combinations_with_replacement as multisets
from math import comb, isqrt, prod
from pathlib import Path
from rank import small, table

ROOT = Path(__file__).resolve().parent
CAP = 7
LIMIT = 160
FIRST = 10001
SCALE = 10**18
PATTERNS = (0, 1, 32, 72, 48)


def upward(a, b):
    return (a + b - 1) // b


@lru_cache(None)
def mass(p, r):
    # Floor the number of complete bases to an even number. Use a single
    # basis when there are no pairs. Return an upper bound scaled by SCALE.
    k = p // 2
    if k == 0:
        return upward(SCALE, 2**r)
    return upward(SCALE * comb(2 * k, k) ** r, 4 ** (k * r))


def weighted(U, p, loss=0):
    return sum(x * mass(p, j - loss) for j, x in U.items())


def components():
    top = isqrt((9 * LIMIT) ** 3)
    phi = list(range(top + 1))
    for i in range(2, top + 1):
        if phi[i] == i:
            for j in range(i, top + 1, i):
                phi[j] -= phi[j] // i
    return {
        i: phi[i] // 2 for i in range(3, top + 1, 2) if i % 5 and phi[i] <= 8 * LIMIT
    }


N = components()


def cumulative(r):
    W = [1, 0, 0, 0, 0]
    for d, x in N.items():
        if x > 4 * r:
            continue
        B = [1] + [comb(x, j) if x <= j * r else 0 for j in range(1, 5)]
        W = [sum(W[k - j] * B[j] for j in range(k + 1)) for k in range(5)]
    return sum(a * b for a, b in zip(W, PATTERNS))


def tail():
    # (3/5) bounds the ratio of the displayed series for j >= LIMIT+1.
    j = LIMIT + 1
    assert 5 * (j + 1) ** 10 < 6 * j**10
    return upward(SCALE * 200 * 108**4 * j**10 * 5, 2 ** (j - 1) * 2)


def large(cache):
    q = tail()
    low = 0
    for D, U in cache.items():
        p = (FIRST - 3) // (4 * sum(N[d] for d in set(D)))
        low += weighted(U, p)
    prev = cumulative(CAP - 1)
    hi = 0
    for j in range(CAP, LIMIT + 1):
        cur = cumulative(j)
        hi += upward((cur - prev) * mass((FIRST - 3) // (16 * j), j), j)
        prev = cur
    print(
        "large (numerators, denominator %d)" % SCALE,
        "small-rank",
        low,
        "other",
        hi,
        "tail",
        q,
    )
    return low + hi + q


def middle(n, cache):
    Q = tail()
    L = [d for d in N if n % d == 0]
    for s in range(1, 5):
        for D in multisets(L, s):
            M = Counter(D)
            length = sum(N[j] for j in M)
            loss = int(2 * length == n - 1)
            p = (n - 3) // (4 * length)
            if D in cache:
                Q += weighted(cache[D], p, loss)
                continue
            c = prod(comb(N[j], k) for j, k in M.items()) * PATTERNS[s]
            if not c:
                continue
            r = max(upward(N[j], k) for j, k in M.items())
            assert r >= CAP
            if r <= LIMIT:
                Q += upward(c * mass(p, r - loss), r)
    return Q


def main():
    assert __debug__
    assert max(d for d in N if N[d] <= 4 * (CAP - 1)) < 128 * (CAP + 1)
    cache = {D: table(D, CAP) for D in small(CAP)}
    for s in range(1, 5):
        L = [d for d in N if N[d] <= 4 * (CAP - 1)]
        for D in multisets(L, s):
            if all(D.count(x) <= N[x] <= (CAP - 1) * D.count(x) for x in set(D)):
                assert D in cache
    print(
        "rank count",
        len(cache),
        sorted(sum(cache.values(), Counter()).items()),
        flush=True,
    )
    # Every summand is rounded up before summation. A simple 0.98 cutoff
    # gives some margin, leaving a few additional orders for the direct test.
    assert large(cache) < SCALE
    bad = [
        n for n in range(7, FIRST, 2) if n % 5 and middle(n, cache) > 98 * SCALE // 100
    ]
    expected = list(map(int, (ROOT / "need.txt").read_text().split()))
    print("parameters for direct test", len(bad), "max", max(bad), flush=True)
    assert bad == expected, (set(bad) - set(expected), set(expected) - set(bad))


if __name__ == "__main__":
    main()
