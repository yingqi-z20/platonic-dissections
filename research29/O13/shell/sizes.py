"""Six shifts at the axial vertices, first tests via directional counts."""

import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "multi"))
from family import A4, I, P, act, G, lin
from itertools import combinations, product, combinations_with_replacement
from collections import Counter, defaultdict
from functools import cache
from time import monotonic

E = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
T = tuple(tuple(E.index(act(g, c)) for c in E) for g in range(48))
H = A4()


def types(k=13, m=1):
    for pairs in combinations_with_replacement(
        [(i, j) for i in range(m, k + 1) for j in range(m, i + 1)], 3
    ):
        if sum(sum(r) for r in pairs) == k:
            yield sum(pairs[::-1], ())


def profiles(a, group=H, labels=False):
    n = len(group)
    B = defaultdict(list)
    for i in range(6 * n // sum(a) + 1):
        for X in combinations(group, i):
            V = tuple(sum(a[T[h][d]] for h in X) for d in range(6))
            if max(V) <= n:
                B[V].append(X)
    return B


def adj(B, n):
    C = Counter(V[0] for V in B)
    return {V: Z for V, Z in B.items() if all(n - v in C for v in V[2:]) and V[0] == n}


@cache
def board(d, c=0):
    qs = {}
    for x in range(d + 1):
        for y in range(-x, x + 1):
            b = x - abs(y)
            for z in range(-b, b + 1, 2):
                q = (-x, y, z)
                if c == 0 or sum(q) < 0:
                    qs[q] = len(qs)
    return [
        [
            (qs[w], k)
            for k, t in enumerate(E[1:], 1)
            if (w := lin(lin(q, E[0]), t, -1)) in qs
        ]
        for q in qs
    ]


def dfs(B, d=3, c=0, n=len(H), limit=5000):
    rows = board(d, c)
    count = 0
    vals = [None] * len(rows)
    Z = defaultdict(list)
    for v in B:
        Z[v[0]].append(v)

    def visit(i):
        nonlocal count
        count += 1
        if count > limit:
            return "cap"
        if i == len(rows):
            return "yes"
        x = n - sum(vals[j][k] for j, k in rows[i])
        for v in Z[x]:
            vals[i] = v
            a = visit(i + 1)
            if a:
                return a

    return visit(0), count


def summary():
    C = Counter()
    for a in types():
        B = profiles(a)
        U = adj(B, 12)
        L = []
        for d in range(1, 5):
            code, tries = dfs(B, d, limit=20000)
            L.append((code, tries))
            if code != "yes":
                break
        C[str(code) + str(d)] += 1
        print(
            "".join(map(str, a)),
            len(B),
            len(U),
            sum(map(len, U.values())),
            *L,
            flush=True,
        )
    print(C)


if __name__ == "__main__":
    summary()
