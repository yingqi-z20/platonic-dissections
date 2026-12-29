from signheight import base


def motions(f, g):
    B = base(f)
    for l in g:
        k, u, a, m, p, q, v = l.split()
        m = int(m)
        i = int(u)
        L = tuple(
            (h, e, 1 - 2 * ((m >> (j - 2)) & 1) if j >= 2 else 1, b, int(c))
            for j, ((h, e, b), c) in enumerate(zip(B[i], "00" + v))
        )
        yield i, int(k), int(a), m, L


def shape(a, L):
    return tuple(
        (h, e, s if a == 1 or e > 0 else -s, (2 * c + 3 * (s * b < 0)) % 6)
        for h, e, s, b, c in L
    )


def check(f, g):
    from collections import defaultdict

    A = defaultdict(set)
    for i, k, a, m, L in motions(f, g):
        U = tuple(c for h, e, s, b, c in L)
        A[i, a, m].add(U)
        A[i, a, m].add(tuple((-x) % 3 for x in U))
    for S in A.values():
        for x in S:
            for y in S:
                if x != y:
                    assert tuple(-(u + v) % 3 for u, v in zip(x, y)) not in S
    print(
        "angles modulo three, groups, no lines",
        sum(map(len, A.values())),
        len(A),
        flush=True,
    )
