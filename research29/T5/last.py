"""Close the (8,13) limit in apex.md. See last.md, Python integers throughout."""
from collections import Counter
from functools import lru_cache
from itertools import combinations

from apex import R, J, S, P, act, dot, check, candidates, columns, negative, mask, full

p, q, s, r = 8, 13, 14, 21
a = columns(p, q, s, r, R)
b = columns(p, q, s, r, J)


@lru_cache(None)
def minimal(k, fixed, left, right):
    if check(a, b, k, s, fixed, left, right, False) != 'left':
        return frozenset()
    result = set()
    group = right if k == J else left
    for i in group:
        g = tuple(j for j in group if j != i)
        l, m = (left, g) if k == J else (g, right)
        result.update(minimal(k, fixed, l, m))
    return frozenset(result or {group})


def table(k):
    output = {}
    for x, zero, fixed, left, right in candidates(p, q, k, s, height=True):
        result = minimal(k, fixed, left, right)
        assert result
        output.setdefault(x, set()).update(result)
    return output


class Poly(dict):
    """Exponents in four decimal places, total degree at most six."""
    def __add__(self, other):
        if not other:
            return self
        t = Poly(self)
        for i, c in other.items():
            t[i] = t.get(i, 0) + c
        return t

    __radd__ = __add__

    def __mul__(self, other):
        if type(other) is int:
            return Poly({i: c*other for i, c in self.items() if c*other})
        t = Poly()
        for i, x in self.items():
            if x:
                for j, y in other.items():
                    if y:
                        assert degree(i)+degree(j) <= 6
                        t[i+j] = t.get(i+j, 0)+x*y
        return t

    __rmul__ = __mul__

    def __sub__(self, other):
        return self + (-1)*other

    def square(self):
        return self*self


@lru_cache(None)
def degree(key):
    assert 0 <= key < 10000
    return sum(int(i) for i in str(key))


def bad(f, vertices):
    # Even when a barycentric variable vanishes, one strictly negative
    # term must survive on every admissible face.
    if not negative(f):
        return False
    n = len(vertices)
    terms = {sum(1 << i for i in range(n) if j//10**i % 10)
             for j, v in f.items() if v < 0}
    for group in range(1, 1 << n):
        if any(h & group == h for h in terms):
            continue
        if all(any(group >> j & 1 and vertices[j][i] for j in range(n)) for i in range(1, n)):
            return False
    return True


def initial(x):
    # x gives the coordinate ranks. A variable is the minimum (index 0)
    # or one successive gap (all indices > 0).
    n = 1+max(x)
    weights = [sum(j >= i for j in x) for i in range(n)]
    assert all(12 % t == 0 for t in weights)
    return tuple(tuple(int(j == i)*(12//weights[i]) for j in range(n)) for i in range(n))


def split(vertices):
    def length2(pair):
        i, j = pair
        return sum((u-v)**2 for u, v in zip(vertices[i], vertices[j]))
    i, j = max(combinations(range(len(vertices)), 2), key=length2)
    mid = tuple(u+v for u, v in zip(vertices[i], vertices[j]))
    for side in (i, j):
        yield tuple(mid if k == side else tuple(2*y for y in v)
                    for k, v in enumerate(vertices))


def filter_sets(k, mids, x, vertices, groups):
    n = len(vertices)
    z = [Poly({10**j: v[i] for j, v in enumerate(vertices)}) for i in range(n)]
    c = [sum(z[:i+1]) for i in x]
    total = sum(c)
    e = [-1*t for t in c]
    e[3] += total
    e2, t2 = dot(e, e), total.square()
    if bad(9*e2-8*t2, vertices):
        return []
    if k == R and bad(38*t2-27*e2, vertices):
        return []
    if k == J and not mids:
        assert n == 4
        if x[1] == 3 and all(5*v[1] >= 2*sum(v[1:]) for v in vertices):
            return []  # the desired inequalities hold everywhere
    values = sorted(set(i for g in groups for i in g))
    w = {i: [u-v for u, v in zip(act(i, c), c)] for i in values}
    for i in mids:
        w[i+24] = [int(j in (i, 3))*total-2*t for j, t in enumerate(c)]
    size = {i: dot(u, u) for i, u in w.items()}
    forbid = set()
    for i, u in w.items():
        v2 = dot(e, u).square()
        if k == J:
            y = 2*v2-t2*size[i]
        else:
            y = 2*142**2*t2*v2-(115*t2+36*e2).square()*size[i]
        if bad(y, vertices):
            forbid.add(i)
    if any(24+i in forbid for i in mids):
        return []
    groups = [g for g in groups if not forbid.intersection(g)]
    pairs = {pair for g in groups for pair in combinations(g+tuple(24+i for i in mids), 2)}
    for i, j in sorted(pairs, key=lambda h: (h[1] < 24, h)):
        t = dot(w[i], w[j])
        if bad(t, vertices) or bad(4*t.square()-size[i]*size[j], vertices):
            groups = [g for g in groups if (i < 24 and i not in g) or (j < 24 and j not in g)]
            if not groups:
                return []
    return groups


def verify(k, mids, x, groups):
    cnt = Counter()

    def visit(vertices, current, depth):
        cnt[depth] += 1
        left = filter_sets(k, mids, x, vertices, current)
        if not left:
            return
        assert depth < 25, (x, left, vertices)
        for child in split(vertices):
            visit(child, left, depth+1)

    visit(initial(x), groups, 0)
    return sum(cnt.values()), max(cnt)


def axis():
    # Actual labels in a fixed small ball. Use diameter restrictions only.
    x = (0, 1, 0, 0)
    fixed = {i for i in S if tuple(act(i, x)) == x}
    raised = {i for i in S if act(i, x)[3] > x[3]}
    left = sorted(fixed | raised)
    assert 1 in fixed and P[1][3] != 3
    aa = {i: mask(a[i]) for i in left}
    needed = full ^ mask(raised)

    def pack(start, used, choice):
        if used & needed == needed:
            yield choice
        for j in range(start, len(left)):
            i = left[j]
            if not aa[i] & used:
                yield from pack(j+1, used | aa[i], choice | {i})

    assert left[0] == 0
    choices = list(pack(1, aa[0], {0}))
    assert choices == [fixed]
    print('axis', len(choices), *sorted(fixed))


if __name__ == '__main__':
    for k in (J, R):
        groups = table(k)
        assert len(groups) == (4 if k == J else 10)
        for x, sets in sorted(groups.items()):
            if k == R and x == (0, 1, 0, 0):
                axis()
                continue
            print('JR'[1-k], ''.join(map(str, x)), len(sets), end=' ')
            if k == J:
                print(*verify(k, (), x, sets), *verify(k, (1,), x, sets))
            else:
                print(*verify(k, (0, 2), x, sets))
    print('PASS')
