"""Replay the binary start and reverse constructions, then move the flat opening.

The test uses horizontal bars only as input. Vertical continuations are rebuilt
independently by taking the least uncovered height. This does not call the
generating-function transition checker in check_start.
"""

from itertools import product
from collections import defaultdict
from check_five import low_box


def program(M, h, reverse):
    r = len(M)
    A = [[0]]
    for m in M:
        A.append(A[-1] + [x + m for x in A[-1]])
    period = 2 * M[-1]
    for j in range(r - 1, 0, -1):
        for theta in range(h[j]):
            low = low_box(theta, M[:j], h[:j])
            if not low:
                continue
            digits = low + [(1, 2) if reverse else (-1, 0)] + [(0, 1)] * (r - j - 1)
            points = tuple(product(*digits))
            if reverse:
                base = theta + (r - j) * period
                heights = A[-1][len(A[j]) :]
            else:
                base = theta + sum(h[j + 1 :])
                heights = A[j]
            yield points, tuple(base + y for y in heights)


def sums(a, M):
    return sum(x * m for x, m in zip(a, M))


def replay(M, h, reverse, extra=0):
    r = len(M)
    P = 2 * M[-1]
    assert h[0] == 0 and M[0] == 1
    for j, (m, v) in enumerate(zip(M, h)):
        assert 2 * v < m and v >= 0
        if j:
            assert not (m % (2 * M[j - 1]) or v % (2 * M[j - 1]))
            assert m > 4 * sum(M[:j])
    main = {sums(a, M): a for a in product((0, 1), repeat=r)}
    pattern = sorted(main)
    allcols = main.copy()
    side = defaultdict(set)
    H = sum(h)
    for digits, heights in program(M, h, reverse):
        X = sorted(sums(a, M) for a in digits)
        assert X == [X[0] + x for x in pattern]
        for a in digits:
            x = sums(a, M)
            b = tuple(v if reverse else 1 - v for v in a)
            assert b[0] in [0, 1] and next(t for t in reversed(b) if t) > 0
            assert sums(b, M) > 0
            assert allcols.setdefault(x, a) == a
            for y in heights:
                assert y >= sums(a, h) and y not in side[x]
                side[x].add(y)
    assert not side[0 if reverse else max(main)]
    if not reverse:
        for x, a in main.items():
            assert side[x] == set(range(sums(a, h), H))
            side[x].update(range(H, H + extra))
    end = max(max(col, default=-1) for col in side.values())
    end = P * (end // P + 4)
    examples = {}
    for x, a in allcols.items():
        f = sums(a, h)
        got = side[x].copy()
        starts = []
        for y in range(f, end + 2 * P):
            if y not in got:
                starts.append(y)
                for t in pattern:
                    assert y + t not in got, (M, h, reverse, x, y, t)
                    got.add(y + t)
        assert [y + P for y in starts if end <= y < end + P] == [
            y for y in starts if end + P <= y < end + 2 * P
        ]
        if x in main:
            cut = end if reverse else H + extra
            assert all(y + pattern[-1] < cut for y in starts if y < cut)
            assert cut in starts
        examples[x] = (starts, side[x])
    return pattern, P, end, examples


def move(M, h):
    """Shift a width-2P flat opening into a column with a periodic tail."""
    pattern, P, end, cols = replay(M, h, True)
    trials = 0
    # All different source masks encountered in a period, including empty.
    masks = {}
    for xs, _ in cols.values():
        starts = tuple(y - end for y in xs if end <= y < end + P)
        for k in range(P):
            rel = tuple(sorted((y - k) % P for y in starts))
            if rel in masks:
                continue
            hold = {y - P + i for y in rel for i in pattern if y - P + i >= 0}
            incoming = {y + i for y in rel for i in pattern if y + i < P}
            assert not hold & incoming and hold | incoming == set(range(P))
            masks[rel] = hold
    length = 2 * P
    full = set(range(length + 1))
    for holds in set(map(frozenset, masks.values())):
        # Explicitly check all rows of this slab, using the leftmost column
        # for the copied tail and the rightmost for the retained old tail.
        for y in range(P):
            j = int(y not in holds)
            hit = {j + t for t in range(length)}
            old = {length} if not j else {0}
            assert not hit & old and hit | old == full
        trials += 1
    return trials


def main():
    assert __debug__
    for M, h in [
        ([1], [0]),
        ([1, 6], [0, 2]),
        ([1, 6, 36], [0, 2, 12]),
        ([1, 8, 48], [0, 2, 16]),
        ([1, 10, 100], [0, 4, 40]),
        ([1, 6, 36, 216], [0, 2, 12, 72]),
        ([1, 8, 64, 512], [0, 2, 16, 128]),
        ([1, 12, 144, 1152], [0, 4, 24, 288]),
        ([1, 10, 100, 1000], [0, 4, 40, 400]),
    ]:
        P = 2 * M[-1]
        for extra in [0, 1, P + 3]:
            replay(M, h, False, extra)
        replay(M, h, True)
        print("binary prefix, extra slots, inverse phase", M, h)
    for M, h in [([1, 6], [0, 2]), ([1, 6, 36], [0, 2, 12]), ([1, 8, 48], [0, 2, 16])]:
        print("moving the flat opening", M, move(M, h), "different boundary masks")


if __name__ == "__main__":
    main()
