"""Enumerate 7021 triples, using the twenty directions of a dodecahedron.

All arithmetic is integral.  The group is generated anew on these directions.
"""
from collections import Counter
from itertools import combinations
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'golden'))
from verify import D, I, Z, one, zero, p, cyc, reflect, dot, sub, check_hull


def key(x):
    return tuple((u.a, u.b) for u in x)


def compose(a, b):
    return tuple(a[t] for t in b)


def group(dirs):
    idx = {v: i for i, v in enumerate(dirs)}
    generators = [tuple(idx[f(v)] for v in dirs)
                  for f in (cyc, reflect, lambda x: (-x[0], x[1], x[2]))]
    orbit = [tuple(range(len(dirs)))]
    seen = set(orbit)
    for u in orbit:
        for g in generators:
            w = compose(g, u)
            if w not in seen:
                seen.add(w)
                orbit.append(w)
    assert len(seen) == 120
    assert {g[0] for g in seen} == set(range(len(dirs)))
    return orbit


def pinned(triple):
    n = len(triple[0])
    a = [[0]*n for _ in range(n)]
    for g in triple:
        for j, i in enumerate(g):
            a[i][j] += 1
    r = 0
    for j in range(n):
        k = next((i for i in range(r, n) if a[i][j]), None)
        if k is None:
            continue
        a[r], a[k] = a[k], a[r]
        for i in range(n):
            if i != r and a[i][j]:
                p0, q0 = a[r][j], a[i][j]
                v = [p0*x - q0*y for x, y in zip(a[i], a[r])]
                d = gcd(*v) or 1
                a[i] = [x//d for x in v]
        r += 1
    return {next(j for j, x in enumerate(row) if x)
            for row in a if sum(bool(x) for x in row) == 1}


def heights():
    """Check the possible horizontal edges and the heights around one pole."""
    check_hull(D, I, 5, 20)
    check_hull(I, D, 3, 12)
    h = lambda v: sum(v, zero)
    for V, levels, horizontal in (
        (D, {one: 6, p+p-one: 3, Z(3): 1}, {one: 3}),
        (I, {p-one: 3, p+one: 3}, {p+one: 3})
    ):
        assert Counter(h(v) for v in V) == levels | {-t:n for t, n in levels.items()}
        dist = {pair: dot(sub(*pair), sub(*pair)) for pair in combinations(V, 2)}
        side = next(t for t in set(dist.values())
                    if all((u-t).sign() >= 0 for u in dist.values()))
        edges = [pair for pair, r in dist.items() if r == side]
        assert len(edges) == 30
        flat = Counter(h(u) for u, v in edges if h(u) == h(v))
        assert flat == horizontal | {-t:n for t, n in horizontal.items()}
        if V == D:
            for u in V:
                if h(u) == p+p-one:
                    nbr = [h(v) for edge in edges if u in edge for v in edge if v != u]
                    assert Counter(nbr) == {Z(3): 1, one: 2}


def check():
    heights()
    sym = group(sorted(D, key=key))
    counts = Counter()
    for a, b in combinations(sym[1:], 2):
        triple = sym[0], a, b
        columns = pinned(triple)
        output = set.intersection(*[{g[i] for i in columns} for g in triple])
        assert output, triple
        counts[len(columns), len(output)] += 1
    assert sum(counts.values()) == 7021
    print('OK', sum(counts.values()), 'triples, (fixed inputs, common outputs)')
    print(sorted(counts.items()))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions.')
    check()
