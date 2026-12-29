"""Exact support, angle and volume-rank tests at a coincident orbit. See matched.md."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import gcd

from nonorbit import P, op, iv, H, orders, act
from regular_a import Poly, dot

S = range(24)
cases = [(6, 12), (6, 13), (6, 16), (7, 12), (7, 16), (7, 17), (8, 13), (9, 17), (11, 15)]
ones = {i: 1 for i in S}


def negative(p):
    return min(p.values(), default=0) < 0 and max(p.values()) <= 0


def cliques(vertices, bad):
    # Enumerate all maximal compatible subsets, in a fixed ordering.
    def visit(remain, chosen):
        if not remain:
            if not any(not (bad[h] & chosen) for h in vertices-chosen):
                yield tuple(sorted(chosen))
            return
        i = min(remain)
        rest = remain-{i}
        yield from visit(rest-bad[i], chosen | {i})
        if rest & bad[i]:
            yield from visit(rest, chosen)
    return tuple(visit(vertices, set()))


@lru_cache(None)
def geometry(x, zero, pair):
    order = list(x)
    diff = [Poly({10**i: 1}) for i in range(4)]
    if zero:
        diff[0] = Poly()
    c = [sum(diff[:i+1]) for i in x]
    total = sum(c)
    dvec = [-1*t for t in c]
    dvec[3] = dvec[3]+total
    d2 = dot(dvec, dvec)
    height = total+c[x.index(min(x[:3]))]-c[3]
    same = []
    v = {}
    n = {}
    ray = {}
    for h in S:
        z = act(h, order)
        if z == order:
            same.append(h)
            continue
        if z[3] <= order[3]:
            continue
        a = [j-k for j, k in zip(act(h, c), c)]
        size = dot(a, a)
        t = dot(dvec, a)
        if negative(d2-size) or negative(t) or negative(4*t.square()-d2*size):
            continue
        if negative(2*t.square()-height.square()*size):
            continue
        v[h] = a
        n[h] = size
        if sum(i != j for i, j in zip(z, order)) == 2:
            ray[h] = z
    bad = {i: set() for i in v}
    for i, j in combinations(v, 2):
        a = dot(v[i], v[j])
        incompatible = negative(a) or negative(4*a.square()-n[i]*n[j])
        if i in ray and j in ray and ray[i] != ray[j] and not pair:
            incompatible = True
        if incompatible:
            bad[i].add(j)
            bad[j].add(i)
    return tuple(same), cliques(set(v), bad)


def reduce_vec(base, v):
    """Integer elimination. Return zero iff v belongs to the rational span."""
    v = v.copy()
    while v:
        k = min(v)
        if k not in base:
            break
        row = base[k]
        a, b = row[k], v[k]
        g = gcd(a, b)
        a //= g
        b //= g
        if a != 1:
            v = {i: t*a for i, t in v.items()}
        for i, t in row.items():
            e = v.get(i, 0)-t*b
            if e:
                v[i] = e
            else:
                v.pop(i, None)
    return v


def append(base, v):
    y = reduce_vec(base, v)
    if y:
        base[min(y)] = y


def columns(first, second, s, r, tag):
    h = (0, first, second) if tag == 0 else (0, s)
    w = [op[i][iv[r]] for i in h] if tag == 0 else h
    return [{op[i][j]: 1 for i in w} for j in S]


def radial(a, b, fixed, first, second, s):
    # Values multiplied by two. All unknowns are real intervals.
    cols = [a[h] for h in first] + [b[h] for h in second]
    rhs = [2]*24
    for k in fixed:
        if P[k][3] != 3:
            continue
        for row in b[k]:
            rhs[row] -= 2
        if s in (8, 12):
            assert op[s][op[s][s]] == 0
            for row in a[k]:
                rhs[row] -= 1
        else:
            cols.append(a[k])
    matrix = [[] for _ in S]
    for i, column in enumerate(cols):
        for row in column:
            matrix[row].append(i)
    lo, hi = [0]*len(cols), [2]*len(cols)
    while True:
        change = False
        for indices, d in zip(matrix, rhs):
            lower = sum(lo[i] for i in indices)
            upper = sum(hi[i] for i in indices)
            if lower > d or upper < d:
                return False
            for i in indices:
                u = max(lo[i], hi[i]+d-upper)
                v = min(hi[i], lo[i]+d-lower)
                if u > lo[i] or v < hi[i]:
                    change = True
                lo[i], hi[i] = u, v
        if not change:
            return True


def cut(a, b, fixed, first, second):
    base = {}
    for i in first:
        append(base, a[i])
    for i in second:
        append(base, b[i])
    if reduce_vec(base, ones):
        return 'one'
    c = Counter()
    for i in fixed:
        c.update(a[i])
        c.update(b[i])
        c.update(b[i])
    if reduce_vec(base, dict(c)):
        return 'angle'
    return ''


def scenarios():
    for order in orders(3):
        x = tuple(order)
        for zero in (False, True):
            if zero and x.count(0) == 3:
                continue  # a vertex
            yield x, zero, False
            if zero and x[:3].count(0) == 1:
                yield x, zero, True


def check(p, q):
    count = Counter()
    for x, zero, pair in scenarios():
        fixed, sets = geometry(x, zero, pair)
        for s in H:
            if s in fixed:
                continue
            for r in range(18, 24):
                a = columns(p, q, s, r, 0)
                b = columns(p, q, s, r, 1)
                for first in sets:
                    for second in sets:
                        if not radial(a, b, fixed, first, second, s):
                            count['radial'] += 1
                            continue
                        reason = cut(a, b, fixed, first, second)
                        if not reason:
                            # The special (1,5,5,5)/16 argument applies.
                            assert zero and pair and x[3] == 0
                            assert sorted(x) == [0, 0, 1, 1]
                            reason = 'midpoint'
                        count[reason] += 1
    return [count[c] for c in ('radial', 'one', 'angle', 'midpoint')]


if __name__ == '__main__':
    assert {s for s in H if s and op[s][op[s][s]] == 0} == {8, 12}
    for p, q in cases:
        counts = check(p, q)
        print(p, q, *counts, flush=True)
    print('PASS')
