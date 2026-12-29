from itertools import permutations
from gaps import *
from collections import Counter
from itertools import product
from functools import cache


@cache
def labelsets(m, U):
    assert len(U) in (1, 2)
    if len(U) == 1:
        assert gcd(*U[0]) == 1
    A = [key(U, 0, j) for j in range(m)]
    if len(U) == 2:
        # check rank of the parametric directions over Z/13.
        assert any((a * d - b * c) % 13 for (a, b), (c, d) in combinations(A, 2))
    W = set()
    for x in product(range(13), repeat=len(U)):
        if not any(x):
            continue
        W.add(tuple(sum(a * b for a, b in zip(y, x)) % 13 for y in A))
    return W


def normalized(v):
    s = next((x for x in v if x), 0)
    if not s:
        return None
    return tuple(x * pow(s, -1, 13) % 13 for x in v)


def choices(m, U, extra):
    # Labels modulo 13, up to translation and nonzero scale
    V = set()
    for B in labelsets(m, U) | {(0,) * m}:
        A = normalized(B)
        if A is None:
            for x in product(range(13), repeat=extra):
                y = normalized(B + x)
                if y:
                    V.add(y)
        elif B == A:
            for x in product(range(13), repeat=extra):
                V.add(A + x)
    return V


def allpartners(m, U, extra):
    P = {}
    for i, j in combinations(range(m + extra), 2):
        w = key(U, i, j) if j < m else (-1, i, j)
        P.setdefault(w, []).append((i, j))
    return list(P.values())


def viable(m, U, extra):
    W = allpartners(m, U, extra)
    for T in choices(m, U, extra):
        if sum(n * n // 4 for n in Counter(T).values()) >= 13:
            yield 0, T
        freq = Counter()
        for L in W:
            i, j = L[0]
            a = abs(T[i] - T[j])
            freq[min(a, 13 - a)] += 1
        for d, n in freq.items():
            if d and n >= 13:
                yield d, T


def parts(k, a=1):
    if not k:
        yield ()
    for j in range(a, k + 1):
        for x in parts(k - j, j):
            yield (j,) + x


def norm(A):
    return sum(x * x for x in A)


def ways(L):
    # Remap first occupied to 0 and another to 1 in each table separately. Difference profiles invariant up to multiplication.
    T = Counter()
    for W in permutations(range(2, 13), len(L) - 2):
        A = (0, 1) + W
        if any(A[i] > A[i + 1] and L[i] == L[i + 1] for i in range(1, len(L) - 1)):
            continue
        v = [0] * 6
        for i, a in enumerate(A):
            for j, b in enumerate(A[:i]):
                d = abs(a - b)
                v[min(13 - d, d) - 1] += L[i] * L[j]
        T[tuple(v)] += 1
    return T


def cycle(x):
    return tuple(x[min(2 * i % 13, 13 - 2 * i % 13) - 1] for i in range(1, 7))


def zero_coarse():
    count = 0
    for m in range(7, 13):
        n = 13 - m
        for P in parts(m):
            for Q in parts(n):
                if len(P) < 2 or norm(P) - norm(Q) != 13 * (m - n):
                    continue
                assert len(Q) >= 2
                X, Y = ways(P), ways(Q)
                V = set(Y)
                for _ in range(5):
                    V |= {cycle(t) for t in V}
                assert not X.keys() & V
                count += 1
    print("coarse autocorrelation shapes", count, flush=True)


def check_edges(geometry):
    first = Counter()
    end = Counter()
    for m, b, U in geometry:
        for e in range(1, 2 + (11 - 2 * m + b.bit_count()) // 2):
            if m + e < 8:
                continue
            for d, Y in viable(m, U, e):
                assert not any(Y[:m])
                first[m, e] += 1
                if not d:
                    continue
                assert (m, e) in [(7, 2), (5, 3)]
                assert all(min(x, 13 - x) == d for x in Y[m:])
                assert (m - 1) * e < 13 and (e - 1) * m < 13
                assert 2 * (m + e) - b.bit_count() == 13
                end[m, e] += 1
    print("possible digit labels", first, "last digit", end, flush=True)


def write_cases(geometry, out):
    n = 0
    for i, (m, b, U) in enumerate(geometry):
        for e in range(1, 2 + (11 - 2 * m + b.bit_count()) // 2):
            for y in sorted(choices(m, U, e)):
                print(i, m, b, e, *y, file=out)
                n += 1
    print("geometry and residue pairs", n, flush=True)
