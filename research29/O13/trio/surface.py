from ratios import *
import numpy as np
from scipy.optimize import linprog
from functools import cache

U = ((1, 1, 1), (1, 1, 0))


@cache
def aim(u):
    return faces(u)


def products(r, i, y):
    return sum(a * b for a, b in zip(r[3 * i : 3 * i + 3], y))


@cache
def germ(R, u):
    D = aim(u)
    ans = []
    for y in D:
        N = [
            f for f in aim(U[0]) if sum(a * b for a, b in zip(f, y)) == sum(map(abs, y))
        ]
        seen = set()
        for i in range(3):
            z = tuple(products(r, i, f) for f in N for r in R)
            if z in seen:
                continue
            seen.add(z)
            same = [
                j
                for j in range(3)
                if all(products(r, j, f) == products(r, i, f) for f in N for r in R)
            ]
            bad = False
            for j in range(3):
                for f in N:
                    d = [products(r, i, f) - products(r, j, f) for r in R]
                    if max(d) <= 0 and min(d) < 0:
                        bad = True
            if not bad:
                ans.append((y, tuple(same)))
    return ans


@cache
def actcol(mask, u, y):
    B = aim(u)
    W = np.zeros(len(B))
    for t in range(48):
        if mask >> t & 1:
            W[B.index(apply(t, y))] += 1
    return W


def check(S, R, u, typ=2):
    L = germ(tuple(R), u)
    T = aim(u)
    A = []
    F = []
    for y, h in L:
        A.append(sum(actcol(S[i], u, y) for i in h))
        F.append(2 in h and y[abs(typ) - 1] == (1 if typ > 0 else -1))
    M = np.stack(A, axis=1)
    rhs = np.ones(len(T))
    if np.linalg.matrix_rank(M) < np.linalg.matrix_rank(np.column_stack([M, rhs])):
        return -1
    # maximize common interior margin of the mandatory C labels
    r = linprog(
        [0.0] * len(F) + [-1.0],
        A_ub=np.column_stack([-np.eye(len(F)), np.array(F, float)]),
        b_ub=np.zeros(len(F)),
        A_eq=np.column_stack([M, np.zeros(len(T))]),
        b_eq=rhs,
        method="highs",
        bounds=(0.0, 1.0),
    )
    return -2 if not r.success else int(-r.fun > 1e-6)


if __name__ == "__main__":
    from random import Random
    from collections import Counter

    for n, a, W, R in parse(open("a2.out")):
        print(n, len(W), [len(germ(tuple(R), u)) for u in U])
        print(
            Counter(
                tuple(check(s, R, u) for u in U)
                for s in Random(4).sample(W, min(300, len(W)))
            ),
            flush=True,
        )
