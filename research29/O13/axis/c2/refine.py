from functools import cache
from itertools import product


def records(f):
    for line in f:
        j, m, *v = map(int, line.split())
        assert (
            j == 1
            and sum(v[:13]) == m
            and sum(v[13:]) == 13 - m
            and v[0] >= 1
            and v[13] >= 1
        )
        assert all(
            sum(
                v[i] * v[(i + j) % 13] - v[i + 13] * v[13 + (i + j) % 13]
                for i in range(13)
            )
            == 2 * m - 13
            for j in range(13)
        )
        yield (
            m,
            tuple(
                (i, x - (i == 0), y - (i == 0))
                for i, (x, y) in enumerate(zip(v[:13], v[13:]))
                if x + y > 2 * (i == 0)
            ),
        )


@cache
def split(x, p, q, lo=(0, 1)):
    if p + q == 0:
        return ((),)
    return tuple(
        ((x, a, b),) + r
        for a in range(p + 1)
        for b in range(q + 1)
        if (a, b) >= lo
        for r in split(x, p - a, q - b, (a, b))
    )


def tables(f):
    for m, L in records(f):
        for U in product(*(split(*z) for z in L)):
            W = sum(U, ())
            if min(p + q for x, p, q in W) > 1 or max(p + q for x, p, q in W) < 2:
                continue
            if not any(p == q for x, p, q in W):
                if not any(
                    (a - b) * (p - q) > 0 and (p - q) % (a - b) == 0
                    for i, (_, p, q) in enumerate(W)
                    for k, (_, a, b) in enumerate(W)
                    if i != k and a + b >= 2
                ):
                    continue
            yield m, W + ((0, 1, 1),)
