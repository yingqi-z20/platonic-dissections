from faces import *
from math import lcm
from functools import cmp_to_key


def primitive(x):
    n = gcd(*x)
    assert n
    return tuple(t // n for t in x)


def basis(lines):
    L = []
    for s in lines:
        i, k, *W = map(int, s.split())
        assert len(W) == (6 - k) * 6
        rows = [tuple(W[j : j + 6]) for j in range(0, len(W), 6)]
        pivots = {next(j for j, x in enumerate(r) if x): r for r in rows}
        D = lcm(*(r[j] for j, r in pivots.items()))
        V = []
        for h in range(6):
            if h in pivots:
                continue
            v = [0] * 6
            v[h] = D
            for j, r in pivots.items():
                v[j] = -r[h] * (D // r[j])
            assert all(sum(a * b for a, b in zip(r, v)) == 0 for r in rows)
            V.append(zero + primitive(v))
        assert len(V) == k
        yield i, V


def fresh(R):
    return all(
        any(r[j : j + 3] != r[k : k + 3] for r in R)
        for j, k in combinations((0, 3, 6), 2)
    )


def circle(V):
    if len(V) == 1:
        for z in (1, -1):
            yield [scale(V[0], z)]
        return
    a, b = V
    cuts = {(1, 0), (0, 1)}
    for i, j in combinations((0, 3, 6), 2):
        for v in F:

            def val(r):
                return sum((r[i + m] - r[j + m]) * v[m] for m in range(3))

            x, y = val(a), val(b)
            if x or y:
                cuts.add(primitive((y, -x)))
    cuts.update([(-x, -y) for x, y in cuts])

    def cmp(p, q):
        u, v = p
        x, y = q
        z = int(v < 0 or v == 0 and u < 0) - int(y < 0 or y == 0 and x < 0)
        return z or x * v - y * u

    P = sorted(cuts, key=cmp_to_key(cmp))
    for (u, v), (x, y) in zip(P, P[1:] + P[:1]):
        assert u * y - v * x > 0

        def ray(r, s):
            return primitive(lin(scale(a, r), b, s))

        yield [ray(u, v)]
        yield [ray(u, v), ray(x, y)]


def low(lines):
    for i, V in basis(lines):
        if len(V) > 2:
            continue
        for R in circle(V):
            if fresh(R):
                yield i, 0, 0, R


def show(L, f=sys.stdout):
    for i, A, C, R in L:
        print(i, A, C, len(R), *sum(R, ()), file=f)


if __name__ == "__main__":
    show(low(open("vertex.out")))
