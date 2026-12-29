from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent / "certificate"))
from geometry import *
from math import gcd
from collections import Counter, defaultdict
from functools import cache


def amask(x):
    return tuple(i for i in range(48) if x >> i & 1)


def act(g, z):
    return tuple((1 if v > 0 else -1) * z[abs(v) - 1] for v in G[I[g]])


F = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]


def columns(A):
    U = amask(A)
    for f in F:
        V = [act(g, f) for g in U]
        yield tuple(V.count(y) - V.count(F[3]) for y in F[:3])


def det(v):
    a, b, c = v
    return sum(
        a[i] * (b[(i + 1) % 3] * c[(i + 2) % 3] - b[(i + 2) % 3] * c[(i + 1) % 3])
        for i in range(3)
    )


def polys(S):
    P = [list(columns(A)) for A in S]
    for J in combinations(range(4), 3):
        z = {}
        for t in product(range(3), repeat=3):
            d = det([P[i][j] for i, j in zip(t, J)])
            if not d:
                continue
            v = tuple(
                sum(F[j][a] for i, j in zip(t, J) if i == r)
                for r in (1, 2)
                for a in range(3)
            )
            z[v] = z.get(v, 0) + d
        yield tuple((u, c) for u, c in z.items() if c)


def load(src):
    for i, s in enumerate(src):
        a, b, c, A, B, C, *D = s.split()
        yield i, (int(a), int(b), int(c)), (int(A), int(B), int(C)), D


if __name__ == "__main__":
    f = Counter()
    for i, s, T, D in load(open("inventory.txt")):
        P = list(polys(T))
        f[(s, max(map(len, P)) == 0)] += 1
    print(f)


def forms_file(src, out):
    for i, s, T, D in load(src):
        P = list(polys(T))
        print(i, len(P), file=out)
        for Z in P:
            print(len(Z), *(a for u, c in Z for a in (c,) + u), file=out)
