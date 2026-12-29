"""Test a moving radix-five digit atop binary digits. Pure Python."""

from itertools import product
from collections import defaultdict


def run(theta, M, h, invert):
    def level(i):
        return (i * h - theta + M - 1) // M

    if level(4) == 0:
        return
    if not invert:
        # Find a flat block to the left.
        x = 0
        while level(x) != level(x - 4):
            x -= 1
            assert x >= -80
        lo = level(x)
        while True:
            while level(x + 1) == lo:
                x += 1
            yield x - 4, lo
            if x + 1 <= 4:
                if level(x + 1) == 1:
                    return
            else:
                raise AssertionError
            lo += 1
            x += 1
    else:
        x = 4
        while level(x) != level(x + 4):
            x += 1
            assert x <= 84
        lo = level(x)
        while True:
            while level(x - 1) == lo:
                x -= 1
            yield x, lo
            if x - 1 >= 0:
                if level(x - 1) == 0:
                    return
            else:
                raise AssertionError
            lo -= 1
            x -= 1


def run_check():
    lo, hi = 100, -100
    for M in range(2, 180):
        for h in range(1, M):
            if not 23 * M <= 100 * h <= 24 * M:
                continue
            for theta in range(M):
                for inv in (False, True):
                    lev = lambda i: (h * i - theta + M - 1) // M
                    actual = {}
                    for x, l in run(theta, M, h, inv):
                        lo = min(lo, x)
                        hi = max(hi, x + 4)
                        for a in range(x, x + 5):
                            assert actual.get(a, lev(a)) == l
                            actual[a] = l + 1 - 2 * inv
                    assert all(
                        actual.get(x, lev(x)) == lev(0 if inv else 4) for x in range(5)
                    )
    print("five-column moves both ways, range", lo, hi)


def low_box(t, M, h):
    if t % 2:
        return
    b = [(0, 1)]
    for i in range(1, len(M)):
        v = t % (2 * M[i])
        if v < M[i]:
            b.append((-1, 0) if v < h[i] else (0, 1))
        elif v < M[i] + h[i]:
            b.append((1, 2))
        else:
            return
    return b


def example(M, h, invert):
    b = [2] * (len(M) - 1) + [5]
    assert all(m > 2 * t >= 0 for m, t in zip(M, h))
    assert 23 * M[-1] <= 100 * h[-1] <= 24 * M[-1]
    periods = [1] + [d * m for d, m in zip(b, M)]
    assert all(m % u == t % u == 0 for m, t, u in zip(M, h, periods))
    P = periods[-1]
    A = [[0]]
    for step, d in zip(M, b):
        A.append([q + k * step for k in range(d) for q in A[-1]])
    F = {}
    used = defaultdict(set)
    count = 0

    def value(a, steps):
        return sum(x * s for x, s in zip(a, steps))

    def place(box, base, shape):
        nonlocal count
        count += len(shape)
        xx = list(product(*box))
        first = value(xx[0], M)
        assert sorted(value(t, M) for t in xx) == [first + x for x in A[-1]]
        for a in xx:
            x = value(a, M)
            if x in F:
                assert F[x] == value(a, h)
            F[x] = value(a, h)
            for t in shape:
                y = base + t
                assert y >= F[x] and y not in used[x]
                used[x].add(y)

    for j in reversed(range(1, len(M))):
        for theta in range(M[j]):
            low = low_box(theta, M[:j], h[:j])
            if not low:
                continue
            if j == len(M) - 1:
                moves = run(theta, M[j], h[j], invert)
            elif theta < h[j]:
                moves = [(1, 1) if invert else (-1, 0)]
            else:
                continue
            for hop, (x, l) in enumerate(moves):
                bx = low + [range(x, x + b[j])] + [range(d) for d in b[j + 1 :]]
                if invert:
                    base = (
                        theta + (l - 1) * M[j] + P * (20 * (len(M) - j - 1) + hop + 2)
                    )
                    shape = A[-1][len(A[j]) :]
                else:
                    base = (
                        theta
                        + l * M[j]
                        + sum(m * (k - 1) for m, k in zip(h[j + 1 :], b[j + 1 :]))
                    )
                    shape = A[j]
                place(bx, base, shape)
    H = sum(t * (d - 1) for t, d in zip(h, b))
    for a in product(*map(range, b)):
        x, f = value(a, M), value(a, h)
        if not invert:
            assert used[x] == set(range(f, H))
        F[x] = f
    cut = max((max(v, default=-1) for v in used.values()), default=-1)
    end = (cut // P + 3) * P
    for x, f in F.items():
        col = used[x]
        for y in range(f, end):
            if y not in col:
                for z in A[-1]:
                    assert y + z not in col, (M, h, x, y, z)
                    col.add(y + z)
        if invert and x in A[-1]:
            assert max(col) == end - 1
    print(
        "five+binary",
        M,
        h,
        "inverse" if invert else "first-point",
        len(F),
        "columns,",
        count,
        "side tiles",
    )


if __name__ == "__main__":
    assert __debug__
    run_check()
    for M, h in [
        ([1, 26], [0, 6]),
        ([1, 60], [0, 14]),
        ([1, 6, 204], [0, 2, 48]),
        ([1, 8, 208], [0, 2, 48]),
    ]:
        for inv in (False, True):
            example(M, h, inv)
