from low import *

axes = (1, -1, 2, -2, 3, -3)
H = amask(452733173865)


def map_axes(a, c=None):
    return next(g for g in range(48) if ev(g, 1) == a and (c is None or ev(g, 2) == c))


@cache
def inward(a):
    g = map_axes(a)
    p, q, r, s = [act(g, x) for x in [(1, 1, 0), (1, 0, 1), (1, -1, 0), (1, 0, -1)]]
    return [[p, q, r, s], [p], [q], [r], [s], [p, q], [q, r], [r, s], [s, p]]


def products(a, c):
    for X in inward(a):
        for Y in inward(c):
            if c == a:
                R = [zero + scale(x, -1) + zero for x in X] + [
                    zero + zero + scale(y, -1) for y in Y
                ]
            else:
                R = [x + zero + zero for x in X] + [zero + zero + y for y in Y]
            yield R


def adjacent(a, c):
    for g in range(48):
        if ev(g, 1) != a or ev(g, 2) != c:
            continue
        # v=(a,b,c), u=(a-m,b+m,c), c>=0 in local frame.
        # Variables are (a-b-c, a+b-c, 2m-a+b-c, c).
        R = []
        for x, y, z, h in [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]:
            v = (x + y + 2 * h, y - x, 2 * h)
            u = (y - z, y + z + 2 * h, 2 * h)
            R.append(primitive(act(g, v) + zero + act(g, u)))
        for i in range(1, 16):
            S = [v for j, v in enumerate(R) if i >> j & 1]
            if fresh(S):
                yield S


def edge():
    for h in H:
        v = act(h, (1, 1, 0))
        for mid in (0, 1, 2):

            def ray(a, b):
                V = [zero, scale(v, b)]
                V.insert(mid, scale(v, a))
                return sum(V, ())

            # Direction and reverse are both included.
            x, y, z = ray(0, 1), ray(1, 2), ray(1, 1)
            yield [x, y]
            yield [y]
            yield [y, z]


def high(src):
    W = list(load(open(root / "inventory.txt")))
    for i, V in basis(src):
        if len(V) <= 2:
            continue
        _, s, T, D = W[i]
        assert s == (6, 4, 3)
        A, B, C = map(amask, T)
        for a in axes:
            if len({ev(g, a) for g in A}) == 6:
                for R in products(a, a):
                    yield i, a, 0, R
            if "1,0" in D:
                for c in axes:
                    if a == c:
                        continue
                    if set(ev(g, c) for g in C) & set(ev(g, a) for g in A):
                        continue
                    if any(
                        sum(ev(g, a) == u for g in A)
                        + 2 * sum(ev(g, c) == u for g in C)
                        != 2
                        for u in axes
                    ):
                        continue
                    for R in products(a, c) if a == -c else adjacent(a, c):
                        yield i, a, c, R
        for R in edge():
            yield i, 0, 0, R


if __name__ == "__main__":
    show(high(open("vertex.out")))
