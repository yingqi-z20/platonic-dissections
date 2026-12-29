"""Generate subgroups, orientation tables and ray descriptions."""

import sys
from itertools import permutations, combinations, product
from functools import lru_cache

G = [
    tuple(-x if j >> b & 1 else x for b, x in enumerate(p))
    for p in permutations((1, 2, 3))
    for j in range(8)
]


def ev(g, s):
    return G[g][s - 1] if s > 0 else -G[g][-1 - s]


P = [[G.index(tuple(ev(g, s) for s in h)) for h in G] for g in range(48)]
I = [r.index(0) for r in P]


def bits(q):
    return sum(1 << x for x in q)


def left(g, S):
    return tuple(sorted(P[g][x] for x in S))


def right(S, g):
    return tuple(sorted(P[x][g] for x in S))


def closure(U):
    S = {0}
    todo = [0]
    while todo:
        x = todo.pop()
        for u in U:
            y = P[x][u]
            if y not in S:
                todo.append(y)
                S.add(y)
    return tuple(sorted(S))


@lru_cache(None)
def groups():
    result = {(0,)}
    todo = [(0,)]
    while todo:
        H = todo.pop()
        for g in range(1, 48):
            if g in H:
                continue
            K = closure(H + (g,))
            if K not in result:
                result.add(K)
                todo.append(K)
    return sorted(result)


@lru_cache(None)
def cosets(n):
    return sorted({right(H, g) for H in groups() if len(H) == n for g in range(48)})


def parity(S):
    k = 0
    for x in S:
        k ^= 1 << (x // 8)
    return k


def tables(n):
    a, b, c = n
    for A in groups():
        if len(A) != a:
            continue
        for B in cosets(b):
            if min(left(g, B) for g in A) != B:
                continue
            stab = [g for g in A if left(g, B) == B]
            p = parity(A + B)
            for C in cosets(c):
                if (p ^ parity(C)).bit_count() != 3:
                    continue
                if any(left(g, C) < C for g in stab):
                    continue
                yield A, B, C


def ordinary(ac):
    for A, B, C in tables((8, 3, 2)):
        R = {ev(g, 1) for g in A}
        T = {ev(g, ac) for g in C}
        if len(R) == 4 and len(T) == 2 and not R & T:
            yield A, B, C


zero = (0, 0, 0)


def faces(V):
    for i in range(1, 1 << len(V)):
        yield tuple(x for j, x in enumerate(V) if i >> j & 1)


def lin(v, w, m=1):
    return tuple(a + m * b for a, b in zip(v, w))


def scale(v, m):
    return tuple(m * a for a in v)


def line(m, breaks=((0, 1), (1, 2), (1, 1))):
    def t(p, q):
        w = [zero, (q, q, 0)]
        w.insert(m, (p, p, 0))
        return tuple(w)

    for lo, hi in zip(breaks, breaks[1:]):
        yield (t(*lo), t(*hi))
        if hi[0] != hi[1]:
            yield (t(*hi),)


def job(id, tables, rays, s=0):
    A = list(tables)
    T = list(rays)
    print(id, s, len(A), len(T))
    for a, b, c in A:
        print(bits(a), bits(b), bits(c))
    for r in T:
        print(len(r), *(x for t in r for w in t for x in w))


def allopp():
    K = [h for h in range(48) if ev(h, 1) == 1]

    def rot(h, v):
        return tuple((1 if s > 0 else -1) * v[abs(s) - 1] for s in G[h])

    def W(s):
        return tuple(faces(((s, 0, 0), (s, 1, 0), (2 * s, 1, 1))))

    for v in W(1):
        J = [h for h in K if all(rot(h, u) == u for u in v)]
        for w in sorted({tuple(rot(h, u) for u in V) for h in K for V in W(-1)}):
            if min(tuple(rot(h, u) for u in w) for h in J) != w:
                continue
            yield tuple((x, zero, zero) for x in v) + tuple((zero, zero, x) for x in w)


def alladj():
    # D=a-b,S=a+b,T=2m-a-b all >=c >=0.
    for R in faces(
        (
            ((1, -1, 0), zero, (1, -1, 0)),
            ((1, 1, 0), zero, (0, 2, 0)),
            (zero, zero, (-1, 1, 0)),
            ((1, 0, 1), zero, (0, 1, 1)),
        )
    ):
        if all(any(any(t[j]) for t in R) for j in (0, 2)) and any(
            t[0] != t[2] for t in R
        ):
            yield R


def alleq():
    # Three distinct axes used. Orthogonal triple or one pair of opposites.
    X = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    yield (X,)
    for j in range(3):
        yield tuple(
            tuple((s, 1, 0) if l == (j + s) % 3 else zero for l in range(3))
            for s in (1, -1)
        )
