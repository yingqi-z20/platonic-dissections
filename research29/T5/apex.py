"""Noncoincident apex orbits in the fB -> E limit. See apex.md."""
from collections import Counter
from functools import lru_cache
from itertools import combinations

from matched import P, S, H, Poly, act, dot, cliques, negative, scenarios
from matched import append, reduce_vec, ones, columns

R, J, r = 0, 1, 21
assert P[r] == (3, 1, 2, 0)
full = (1 << 24) - 1


@lru_cache(None)
def geometry(x, zero, mids=False, height=False):
    # x is the order of b (R) or c (J). Angles are measured at this point.
    diff = [Poly({10**i: 1}) for i in range(4)]
    if zero:
        diff[0] = Poly()
    c = [sum(diff[:i+1]) for i in x]
    total = sum(c)
    e = [-1*t for t in c]
    e[3] += total
    d2 = dot(e, e)
    v, size, ray, position = {}, {}, {}, {}
    fixed = []
    for h in range(27 if mids else 24):
        if h < 24:
            z = tuple(act(h, x))
            if z == x:
                fixed.append(h)
                continue
            if z[3] <= x[3]:
                continue
            a = [y-t for y, t in zip(act(h, c), c)]
            position[h] = z
            if sum(y != t for y, t in zip(z, x)) == 2:
                ray[h] = z
        else:
            # Two times the vector to M_i
            a = [int(i in (h-24, 3))*total-2*t for i, t in enumerate(c)]
        n = dot(a, a)
        t = dot(e, a)
        if negative((1 if h < 24 else 4)*d2-n) or negative(t) or negative(4*t.square()-d2*n):
            continue
        if height and negative(2*t.square()-total.square()*n):
            continue
        v[h], size[h] = a, n
    eq = []
    bad = {i: set() for i in v}
    for i, j in combinations(v, 2):
        a = dot(v[i], v[j])
        check = 4*a.square()-size[i]*size[j]
        incompatible = negative(a) or negative(check)
        if negative(2*a-size[i]) and negative(2*a-size[j]):
            incompatible = True
        if i in ray and j in ray and ray[i] != ray[j]:
            incompatible = True
        if incompatible:
            bad[i].add(j)
            bad[j].add(i)
        elif j < 24 and not any(check.values()):
            eq.append((i, j))

    @lru_cache(None)
    def visit(points):
        result = set()
        for group in cliques(set(points), bad):
            if mids and not {24, 25, 26} <= set(group):
                continue
            needed = {position[h] for i, j in eq if i in group and j in group for h in (i, j)}
            if len(needed) <= 3:
                result.add(tuple(h for h in group if h < 24))
                continue
            for z in sorted(needed):
                result.update(visit(tuple(h for h in group if position.get(h) != z)))
        return sorted(result)
    return tuple(fixed), visit(tuple(v))


def rank(a, b, k, fixed, left, right):
    base = {}
    for i in left:
        append(base, a[i])
    for i in right:
        append(base, b[i])
    if reduce_vec(base, ones):
        return False
    c = Counter()
    for i in fixed:
        c.update((a if k == R else b)[i])
    return not reduce_vec(base, dict(c))


def bounds(cols, d):
    lo = [0]*len(cols)
    hi = [2]*len(cols)
    rows = [[i for i, c in enumerate(cols) if j in c] for j in S]
    while True:
        change = False
        for indices, t in zip(rows, d):
            lower = sum(lo[i] for i in indices)
            upper = sum(hi[i] for i in indices)
            if lower > t or upper < t:
                return False
            for i in indices:
                u = max(lo[i], hi[i]+t-upper)
                v = min(hi[i], lo[i]+t-lower)
                if u != lo[i] or v != hi[i]:
                    change = True
                    lo[i], hi[i] = u, v
        if not change:
            return True


def mask(col):
    return sum(1 << i for i in col)


def prune(a, b, left, right, reserve):
    # All R indices in a sample are a packing of triples. The other
    # indices are V=J+sJ. Any row where V=1 is reserved.
    aa = {i: mask(a[i]) for i in left}
    bb = {i: mask(b[i]) for i in right}
    allow = 0
    for i in right:
        allow |= bb[i]

    def visit(start, y, used):
        if used | allow == full:
            yield y, full ^ used
        for j in range(start, len(left)):
            i = left[j]
            if not aa[i] & (used | reserve):
                yield from visit(j+1, y | (1 << i), used | aa[i])

    rows = list(visit(0, 0, 0))
    while rows:
        ar = av = 0
        for u, v in rows:
            ar |= u
            av |= v
        left1 = tuple(i for i in left if ar & (1 << i))
        right1 = tuple(i for i in right if bb[i] & av == bb[i])
        if right1 == right:
            return left1, right1
        right = right1
        allow = 0
        for i in right:
            allow |= bb[i]
        rows = [(u, v) for u, v in rows if not v & ~allow]
    return None


def check(a, b, k, s, fixed, left, right, strong):
    if not rank(a, b, k, fixed, left, right):
        return 'rank'
    first = left+fixed if k == R else left
    second = right+fixed if k == J else right
    u = prune(a, b, first, second, 0)
    if not u or not set(fixed) <= set(u[k]):
        return 'pack'
    left = tuple(i for i in left if i in u[R])
    right = tuple(i for i in right if i in u[J])
    if not rank(a, b, k, fixed, left, right):
        return 'pack-rank'
    # A direction arbitrarily close to E minus the apex.
    stay = tuple(i for i in fixed if i in H)
    known = stay if strong else (0,)
    reserve = 0
    if k == J:
        for i in known:
            reserve |= mask(b[i])
    first = left+stay if k == R else left
    second = right+stay if k == J else right
    w = prune(a, b, first, second, reserve)
    value = 2 if k == J else 1 if s in (8, 12) else 0
    if not w or (value and not set(known) <= set(w[k])):
        return 'radial-pack'
    d = [2]*24
    cols = []
    for role, group in enumerate(w):
        for i in group:
            col = (a if role == R else b)[i]
            if role == k and i in known and value:
                for j in col:
                    d[j] -= value
            else:
                cols.append(col)
    if not bounds(cols, d):
        return 'radial'
    return 'left'


def candidates(p, q, k, s, strong=False, mids=False, height=False, stats=None):
    a = columns(p, q, s, r, R)
    b = columns(p, q, s, r, J)
    for x, z, pair in scenarios():
        if pair or z and x[:3].count(0) >= 2:
            continue
        fixed, groups = geometry(x, z, mids, height)
        if k == J and s in fixed:
            continue
        other = tuple(i for i in S if act(i, x)[3] > x[3])
        for group in groups:
            left, right = (group, other) if k == R else (other, group)
            why = check(a, b, k, s, fixed, left, right, strong)
            if stats is not None:
                stats[why] += 1
            if why == 'left':
                yield x, z, fixed, left, right


def run(p, q):
    stats = Counter()
    for s in H[1:]:
        def get(k, **kw):
            return list(candidates(p, q, k, s, stats=stats, **kw))
        first = get(R)
        second = get(J)
        label = 'empty'
        if first and second:
            if s in (8, 12):
                assert all(not z or min(x[:3]) > 0 for x, z, *_ in first)
                assert not get(J, strong=True)
                label = 'interior'
            elif (p, q) == (6, 16):
                assert s in (6, 14)
                assert any(all(x.count(max(x)) >= 2 for x, *_ in group)
                           for group in (first, second))
                assert not get(R, mids=True)
                label = 'midpoints'
            else:
                assert (p, q, s) == (8, 13, 14)
                assert all(x[3] == 0 for x, *_ in first+second)
                assert {x for x, *_ in second} == {(1,3,2,0), (2,1,3,0), (2,3,1,0), (3,1,2,0)}
                label = 'open'
        print(p, q, s, len(first), len(second), label)
    print('totals', p, q, *[stats[t] for t in ('rank', 'pack', 'pack-rank', 'radial-pack', 'radial', 'left')])


if __name__ == '__main__':
    for p, q in ((6, 13), (6, 16), (8, 13)):
        run(p, q)
    print('PASS')
