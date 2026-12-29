"""The four-colour, six-direction rod graph. Geometry enters only via the six labels."""
from functools import lru_cache
from itertools import product, combinations, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = tuple(combinations(range(4), 2))
X = tuple((1 << i) ^ (1 << j) for i, j in E)
T = tuple({i: 1, j: (1 if i == 0 else -1)} for i, j in E)
P = tuple(k for k in range(16) if k.bit_count() % 2)
L = (2,) * 6
F = range(12)
small = list(product((2, 3), repeat=6))


@lru_cache(None)
def parity(z):
    u = 0
    for a, x in zip(z, X):
        if a & 1:
            u ^= x
    return u


def colour(z, p):
    u = parity(z) ^ p
    return -1 if u & (u - 1) else u.bit_length() - 1


def step(z, i, d):
    return z[:i] + (z[i] + d,) + z[i + 1:]


def box(w, b=(0,) * 6):
    return list(product(*(range(a, a+t) for a, t in zip(b, w))))


def rods(z, p):
    c = colour(z, p)
    for i, a in enumerate(T):
        if c not in a:
            continue
        for j, b in enumerate(T):
            if c in b:
                yield (step(z, i, a[c]), z, step(z, j, -b[c]))


def sites(B, p):
    return [z for z in B if colour(z, p) >= 0]


def lengths():
    """One side 6; the others 2 or 3."""
    for i in range(6):
        for w in product((2, 3), repeat=5):
            yield w[:i] + (6,) + w[i:]


def central(w):
    B = box(w)
    for i in range(5):
        B.extend(box((2,) * i + (6,) + w[i+1:], (-2,) * i + (-6,) + (0,) * (5-i)))
    return B


def middle(w):
    B = box(w)
    if w.count(3) == 3 and parity(w) == 0:
        i = w.index(2)
        B.extend(box(w[:i] + (6,) + w[i+1:], step((0,) * 6, i, -6)))
    return B


def strip(i, w):
    a = [2] * 6
    a[i], a[(i-1) % 6] = w, 6
    return box(a)


@lru_cache(None)
def ports(p, f, k):
    """A port records k consecutive sites taken in the little cube, outermost first."""
    i, s = divmod(f, 2)
    assert k in (1, 2)
    a = [z for z in box(L) if z[i] == s and colour(z, p) in E[i]]
    assert len(a) == 8
    return tuple((z,) if k == 1 else (z, step(z, i, 1-2*s)) for z in a)


def beyond(x, lo, f):
    i, s = divmod(f, 2)
    z = tuple(a+b for a,b in zip(lo, x[0]))
    return tuple(step(z, i, (2*s-1)*j) for j in range(1, 4-len(x)))


def across(x, f):
    i, s = divmod(f, 2)
    return beyond(x, step((0,) * 6, i, 2-4*s), f)


class Exact:
    def __init__(self, p):
        B = sites(box(L), p)
        assert len(B) == 32
        self.ind = {z: 1 << i for i, z in enumerate(B)}
        self.at = {b: [] for b in self.ind.values()}
        for z in B:
            for r in rods(z, p):
                if all(v in self.ind for v in r):
                    m = sum(self.ind[v] for v in r)
                    assert m.bit_count() == 3
                    for v in r:
                        self.at[self.ind[v]].append(m)
        self.memo = {0: True}

    def search(self, m):
        if m in self.memo:
            return self.memo[m]
        best = 100
        a = m
        while a:
            b = a & -a
            a ^= b
            cand = [t for t in self.at[b] if t & m == t]
            if len(cand) < best:
                todo, best = cand, len(cand)
                if not best:
                    break
        self.memo[m] = any(self.search(m ^ t) for t in todo)
        return self.memo[m]

    def cover(self, holes):
        if len(set(holes)) != len(holes):
            return False
        return self.search((2**32-1) ^ sum(self.ind[z] for z in holes))


@lru_cache(None)
def cube(p):
    return Exact(p)


@lru_cache(None)
def arm(p, f, k):
    """An arm of k ordinary cubes ends here, on face f."""
    if not k:
        return ((),)
    ok = cube(p).cover
    if k == 1:
        return tuple(x for x in ports(p, f, 1) if ok(across(x, f)))
    assert k == 2
    return tuple(x for x in ports(p, f, 2)
                 if all(any(ok(across(x, f) + a) for a in arm(p, g, 1))
                        for g in F if g != (f ^ 1)))


@lru_cache(None)
def fixed(p, f, k):
    """Works for every local continuation of a path on two other faces."""
    ok = cube(p).cover
    fits = []
    for x in ports(p, f, k):
        if all(any(ok(x + a + b) for a, b in product(arm(p, g, l), arm(p, h, (2-k-l) % 3)))
               for g, h in combinations([r for r in F if r != f], 2)
               for l in (0, 1, 2)):
            fits.append(x)
    return tuple(fits)
