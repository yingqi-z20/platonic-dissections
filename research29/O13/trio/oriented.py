from surface import *


def edge(y):
    return tuple((1 if s > 0 else -1) * (i + 1) for i, s in enumerate(y) if s)


def oriented(mask, y):
    F = aim(U[1])
    v = np.zeros(len(F))
    i, j = edge(y)
    for h in range(48):
        if mask >> h & 1:
            v[F.index(apply(h, y))] += 1 if abs(ev(h, i)) < abs(ev(h, j)) else -1
    return v


def checkspace(S, R):
    u = U[1]
    L = germ(tuple(R), u)
    M = np.stack([sum(actcol(S[i], u, y) for i in h) for y, h in L], axis=1)
    allowed = []
    for k, q in enumerate(M.T):
        T = M.copy()
        T[:, k] = 0
        if np.linalg.matrix_rank(
            np.column_stack([T, np.ones(12)])
        ) == np.linalg.matrix_rank(np.column_stack([M, np.ones(12)])):
            allowed.append(L[k])
    Z = [(i, y) for y, h in allowed for i in h]
    D = np.stack([oriented(S[i], y) for i, y in Z], axis=1)
    L0 = [(y, h) for y, h in allowed if len(h) == 2]
    good = []
    for y, (i, j) in L0:
        v = np.zeros(len(Z))
        v[Z.index((i, y))] = 1
        v[Z.index((j, y))] = -1
        if np.linalg.matrix_rank(np.vstack([D, v])) == np.linalg.matrix_rank(D):
            good.append((i, j))
    return any(1 in h for y, h in allowed), tuple(good)


if __name__ == "__main__":
    from random import Random
    from collections import Counter

    for n, a, W, R in parse(open("a2.out")):
        print(
            n,
            Counter(checkspace(s, R) for s in Random(4).sample(W, min(len(W), 600))),
            flush=True,
        )
