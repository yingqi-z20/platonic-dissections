"""Actual near-apex packings. See nonorbit.md."""
from collections import Counter
from itertools import product
from regular_a import PERMS, act

P = PERMS
all_indices = range(24)
op = [[P.index(tuple(p[i] for i in h)) for h in P] for p in P]
iv = [row.index(0) for row in op]
H = tuple(i for i in all_indices if P[i][3] == 3)
v4 = {0, 7, 16, 23}
assert all(op[h][k] in v4 for h in v4 for k in v4)


def orders(j):
    for x in product(range(4), repeat=4):
        if set(x) == set(range(1+max(x))) and x[j] < max(x):
            yield list(x)


def forced(p, q, b):
    same = {h for h in all_indices if act(h, b) == b}
    far = {h for h in all_indices if act(h, b)[3] <= b[0]}
    groups = {h: {h, op[p][h], op[q][h]} for h in all_indices
              if h in same or act(h, b)[0] > b[0]}

    def visit(selected, used):
        if far <= used:
            yield selected
            return
        first = min(far-used)
        for h, t in groups.items():
            if first in t and not used & t:
                yield from visit(selected | {h}, used | t)

    yield from visit({0}, groups[0])


def test():
    for p, q in [(7, 12), (9, 17), (11, 15)]:
        counts = Counter()
        for b in orders(0):
            rows = list(forced(p, q, b))
            if not rows:
                counts['empty'] += 1
                continue
            fixed = [h for h in v4-{0} if act(h, b) == b and all(h in t for t in rows)]
            if fixed:
                counts['turn'] += 1
                continue
            assert b.count(0) == 1 and b[0] == 0, (p, q, b)
            counts['minimum'] += 1
            for t in rows:
                if v4 <= t:
                    counts['square'] += 1
                else:
                    assert len({6, 14, 21} & t) >= 2
                    counts['axis'] += 1
        assert counts['empty'] + counts['turn'] + counts['minimum'] == 49
        print(p, q, *(counts[tag] for tag in ('empty', 'turn', 'minimum', 'square', 'axis')))
    print('PASS')


if __name__ == '__main__':
    test()
