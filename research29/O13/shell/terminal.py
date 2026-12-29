from sizes import *


def unpack(line):
    tag, *w = line.split()
    assert tag == "ex" and len(w) == 6
    return tuple(tuple(g for j, g in enumerate(H) if int(x) >> j & 1) for x in w)


def matrix(A):
    coeff = [[0] * 3 for i in range(3)]
    for D in A:
        for g in D:
            for j, x in enumerate(G[g]):
                coeff[abs(x) - 1][j] += 1 if x > 0 else -1
    return coeff


def det(c):
    return sum(
        c[0][j]
        * (
            c[1][(j + 1) % 3] * c[2][(j - 1) % 3]
            - c[2][(j + 1) % 3] * c[1][(j - 1) % 3]
        )
        for j in range(3)
    )


if __name__ == "__main__":
    for line in sys.stdin:
        A = unpack(line)
        print(det(matrix(A)), A)


def states(A):
    F = []
    for r in range(5):
        for X in combinations(H, r):
            v = [[P[g][h] for h in X for g in A[T[h][d]]] for d in range(6)]
            if all(len(set(l)) == len(l) for l in v):
                F.append(tuple(sum(1 << H.index(y) for y in l) for l in v))
    return F


def visit(A, depth=3, c=0, limit=100000):
    rows = board(depth, c)
    W = defaultdict(list)
    for v in states(A):
        W[v[0]].append(v)
    L = [None] * len(rows)
    count = 0

    def search(i):
        nonlocal count
        count += 1
        if count > limit:
            return None
        if i == len(rows):
            return True
        rem = 4095
        for j, k in rows[i]:
            m = L[j][k]
            if m & ~rem:
                return False
            rem ^= m
        for v in W[rem]:
            L[i] = v
            y = search(i + 1)
            if y is not False:
                return y
        return False

    return search(0), count
