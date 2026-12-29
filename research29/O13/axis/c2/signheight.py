from collections import Counter


def base(f):
    return {
        int(l.split()[0]): tuple(zip(*(iter(map(int, l.split()[1:])),) * 3)) for l in f
    }


def cond(L, H):
    X = Counter()
    D = Counter()
    for h, e, a in L:
        X[h] += a * e
        for k, u, c in L:
            if e == u:
                D[h - k] += e * a * c
    U = [x for x, w in X.items() if w]
    V = [x for x, w in D.items() if w]
    if (
        not U
        or not V
        or max(U) != max(V)
        or X[max(U)] != D[max(V)]
        or min(U) + max(V) < H
    ):
        return False
    return True
