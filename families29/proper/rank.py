"""Rank certificates for the sign-selection lemma. Run with Python 3.10+."""

from itertools import combinations, combinations_with_replacement, product, permutations
from math import comb, gcd, lcm, isqrt, prod
from functools import lru_cache
from collections import Counter
import sys, time, json


@lru_cache(None)
def units(n):
    return [i for i in range(1, (n + 1) // 2) if gcd(i, n) == 1]


@lru_cache(None)
def N(n):
    return len(units(n))


def prime(p):
    return p >= 2 and all(p % j for j in range(2, isqrt(p) + 1))


@lru_cache(None)
def field(d):
    # choose p > 10000, p = 1 mod d, p prime, z order d
    p = 1 + max(1, 10000 // d) * d
    while not prime(p):
        p += d
    a = 2
    while True:
        z = pow(a, (p - 1) // d, p)
        if pow(z, d, p) == 1 and all(
            pow(z, d // j, p) != 1 for j in range(2, d + 1) if d % j == 0
        ):
            break
        a += 1
    return p, z


def signs(k):
    return product((-1, 1), repeat=k)


def system(H):
    s = len(H)
    if s == 1:
        yield 1,
    if s == 2:
        x, y = H
        for a in (-1, 1):
            yield 1, a
            yield y, a * x
            yield 1, a * x
            yield y, a
        for a, b in signs(2):
            yield x + y + a * x * y, b * x * x
            yield b * y * y, x + y + a * x * y
            yield 1 + a * (x + y), b
            yield b, 1 + a * (x + y)
            yield 1 + a * y, 1 + b * x
            yield 1 + a * y, -1 - b * x
    if s == 3:
        for k in range(3):
            i = (k + 1) % 3
            j = (k + 2) % 3
            x, y, z = H[i], H[j], H[k]

            def vec(a, b, c):
                out = [0] * 3
                out[i] = a
                out[j] = b
                out[k] = c
                return tuple(out)

            for a, b in signs(2):
                yield vec(1, a, b * (x + y))
                yield vec(z * y, a * z * x, b * (x + y))
        for i, j, k in permutations(range(3)):
            x, y, z = H[i], H[j], H[k]
            for a, b, c in signs(3):
                out = [0] * 3
                out[i] = x + z + a * z * (x + y)
                out[j] = b * (x + z)
                out[k] = c * x * (x + y)
                yield tuple(out)
    if s == 4:
        for i, j in combinations(range(4), 2):
            k, l = sorted({0, 1, 2, 3} - {i, j})
            x, y, z, w = H[i], H[j], H[k], H[l]
            for a, b, c in signs(3):
                out = [0] * 4
                out[i] = z + w
                out[j] = a * (z + w)
                out[k] = b * w * (x + y)
                out[l] = c * z * (x + y)
                yield tuple(out)


def rank(p, dirs, F, cap):
    # rank modulo p, stop once equal to cap
    pivots = {}
    for where, coeff in zip(dirs, F):
        v = {abs(i): (x if i > 0 else -x) % p for i, x in zip(where, coeff)}
        while v:
            i = min(v)
            x = v.pop(i)
            if not x:
                continue
            if i not in pivots:
                a = pow(x, -1, p)
                pivots[i] = [(j, t * a % p) for j, t in v.items() if t % p]
                if len(pivots) >= cap:
                    return cap
                break
            for j, y in pivots[i]:
                v[j] = (v.get(j, 0) - x * y) % p
    return len(pivots)


def centered(a, m):
    x = a % m
    return x if 2 * x < m else x - m


def sets(D):
    # enumerate class-set orbits via the product of unit groups of distinct orders
    v = lcm(*D)
    L = sorted(set(D))
    B = [
        [tuple(a * (v // d) for a in C) for C in combinations(units(d), D.count(d))]
        for d in L
    ]
    # normalize first element of largest class order to 1, then factor remaining symmetries
    i = max(range(len(L)), key=lambda i: N(L[i]) / D.count(L[i]))
    B[i] = [U for U in B[i] if v // L[i] in U]
    gs = units(v)
    seen = set()
    for C in product(*B):
        A = tuple(sorted(sum(C, ())))
        if A in seen:
            continue
        yield A
        for g in gs:
            if not any(
                x % (v // L[i]) == 0 and abs(centered(x * g, v)) == v // L[i]
                for x in C[i]
            ):
                continue
            seen.add(tuple(sorted(abs(centered(a * g, v)) for a in A)))


def table(D, cap):
    v = lcm(*D)
    p, z = field(v)
    base = max((N(d) + D.count(d) - 1) // D.count(d) for d in set(D))
    H = {
        i: (pow(z, i, p) + pow(z, -i, p)) % p for i in units(v)
    }  # not all positions coprime
    out = Counter()
    for A in sets(D):
        dirs = [tuple(centered(x * g, v) for x in A) for g in units(v)]
        coeff = []
        for S in dirs:
            for i in S:
                if abs(i) not in H:
                    H[abs(i)] = (pow(z, i, p) + pow(z, -i, p)) % p
            coeff.append(list(system([H[abs(i)] for i in S])))
        for F in zip(*coeff):
            out[max(base, rank(p, dirs, F, cap))] += 1
    return out


def small(cap):
    L = [d for d in range(3, 128 * (cap + 1), 2) if d % 5 and N(d) <= 4 * (cap - 1)]
    for s in range(1, 5):
        for D in combinations_with_replacement(L, s):
            if all(D.count(d) <= N(d) <= (cap - 1) * D.count(d) for d in set(D)):
                yield D


if __name__ == "__main__":
    cap = int(sys.argv[1])
    t = time.monotonic()
    with open("rank%d.jsonl" % cap, "w") as fp:
        for i, D in enumerate(small(cap)):
            R = table(D, cap)
            print(json.dumps([D, R]), file=fp, flush=True)
            if i % 30 == 0:
                print(i, D, R, round(time.monotonic() - t, 2), flush=True)
