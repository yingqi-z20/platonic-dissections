from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "odd"))
from lowprime import *


def linear(rows, B):
    for a in rows:
        f = tuple(sum(x * y for x, y in zip(a, Z)) for Z in zip(*B))
        if any(f):
            B = project(B, f)
        if not B:
            return ()
    return B


stats = Counter()


def systems(V):
    n = len(V)
    D = [[] for j in range(13)]
    for i, (x, a, b) in enumerate(V):
        for j, (y, p, q) in enumerate(V):
            w = a * p - b * q
            if w:
                D[(x - y) % 13].append((i, j, w))
    assert len(set(sum(w for i, j, w in u) for u in D)) == 1
    # Each difference class is symmetric in the quotient.
    L = []
    for u in D[1:7]:
        R = [0] * n
        for i, j, w in u:
            R[i] += w
            R[j] -= w
        L.append(R)
    C = linear(L, basis(n))
    stats[len(C[0]) if C else 0] += 1
    if not C:
        return
    seen = set()

    def rec(B):
        if not B or B in seen:
            return
        seen.add(B)
        stats["visits"] += 1
        H = [Counter() for i in range(7)]
        for u in range(7):
            for i, j, w in D[u]:
                H[u][sub(B[i], B[j])] += w
        best = None
        for u in range(1, 7):
            T = H[u].copy()
            T.subtract(H[0])
            P = [f for f, c in T.items() if c > 0]
            if not P:
                continue
            if len(B[0]) == 1:
                return
            N = [f for f, c in T.items() if c < 0]
            assert N
            if len(P) < len(N):
                P, N = N, P
            x = P[0]
            A = {direction(sub(x, y)) for y in N}
            if best is None or len(A) < len(best):
                best = A
            if len(A) == 1:
                break
        if best is None:
            yield B
            return
        for f in best:
            yield from rec(project(B, f))

    yield from rec(C)
