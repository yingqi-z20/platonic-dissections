from modp import jobs
from math import gcd


def end(f, src, sg):
    data = list(jobs(src, sg))
    for line in f:
        num, x, y, d, *h = map(int, line.split())
        assert d == 1
        i, m, T, V = data[num]
        H = h[x] + h[y]
        if any((h[j] * T[1][0] - h[1] * T[j][0]) % 13 for j in range(len(h))):
            continue
        assert (
            gcd(*h) == 1
            and 0 == h[0]
            and all(0 < z < H for z in h[1:])
            and len(h) == len(set(h)) == len(T)
        )
        assert max(h) < 14
        yield num, T, V, tuple(h), H


def write(f, src, sg, dst):
    for num, T, V, h, H in end(f, src, sg):
        assert all(
            p <= 1 and q <= 1 and abs(a) == p and abs(b) == q
            for (_, p, q), (a, b) in zip(T, V)
        )
        L = sorted(
            (w, s, c) for w, (a, b) in zip(h, V) for s, c in ((1, a), (-1, b)) if c
        )
        print(num, *sum(L, ()), file=dst)
