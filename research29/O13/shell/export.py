from stars import *


def save(m, k, out):
    print(*[H.index(P[g][h]) for g in H for h in H], file=out)
    print(*[T[h][d] for h in H for d in range(6)], file=out)
    rows = board(3)
    for row in rows:
        print(len(row), *sum(row, ()), file=out)
    order = sorted(
        (d, j) for j, row in enumerate(rows[1:5], 1) for i, d in row if i == 0
    )
    assert [d for d, j in order] == list(range(2, 6))
    idx = [0] + [next(d - 1 for d, t in order if t == j) for j in range(1, 5)]
    B = [a for a in types(k, 0) if sum(x > 0 for x in a) == m]
    print(len(B), file=out)
    for a in B:
        print(*a, file=out)
        for L, C in domains(a):
            masks = {
                v: [sum(1 << H.index(h) for h in X) for X in Z] for v, Z in C.items()
            }
            for W in patterns(C):
                for X in product(*(masks[v] for v in W)):
                    print(*(X[j] for j in idx), file=out)
        print(-1, file=out)


if __name__ == "__main__":
    save(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 13, sys.stdout)
