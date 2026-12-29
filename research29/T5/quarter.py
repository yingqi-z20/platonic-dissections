"""Exact two-dimensional box checks for the face-centre exclusion.
Adapted from ../../tetra5/face-hit.py for the mixed arm lengths. Standard-library Python only.
Fixed-point intervals are rounded outwards at every operation."""
from math import isqrt
from itertools import product

if not __debug__:
    raise RuntimeError('Assertions are required.')
N = 1 << 36


class I:
    __slots__ = ('a', 'b')

    def __init__(self, a, b):
        self.a = a
        self.b = b

    def __add__(self, y):
        y = toI(y)
        return I(self.a + y.a, self.b + y.b)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.b, -self.a)

    def __sub__(self, y):
        y = toI(y)
        return I(self.a - y.b, self.b - y.a)

    def __rsub__(self, y):
        return toI(y) - self

    def __mul__(self, y):
        if type(y) == int and y >= 0:
            return I(y * self.a, y * self.b)
        y = toI(y)
        z = (self.a * y.a, self.a * y.b, self.b * y.a, self.b * y.b)
        return I(min(z) // N, -(-max(z) // N))

    __rmul__ = __mul__

    def __truediv__(self, y):
        if type(y) == int:
            assert y > 0
            return I(self.a // y, -(-self.b // y))
        assert y.a > 0
        return self * I(N * N // y.b, -(-N * N // y.a))

    def __rtruediv__(self, y):
        return toI(y) / self

    def low(self):
        return I(self.a, self.a)

    def high(self):
        return I(self.b, self.b)


def toI(t):
    return I(t * N, t * N) if type(t) == int else t


def frac(a, b):
    return toI(a) / b


def root(x):
    """sqrt(max(x,0))."""
    x = toI(x)
    return I(isqrt(max(x.a, 0) * N), isqrt(max(x.b, 0) * N) + 1)


def sq(x):
    return x * x


def lower(x, y):
    return x if x.a < y.a else y


def upper(x, y):
    return x if x.b > y.b else y


def tri(p, h, case):
    """Ranges of section 3 and angle inequality (6)."""
    if 5 * p.b <= N or p.a < h.a or 3 * p.a ** 2 + h.a ** 2 > 4 * N * N:
        return 1
    A = root(1 - sq(p) / 2 - sq(h) / 4)
    L = A + p
    if 5 * L.b <= 6 * N:
        return 1
    if A.b * 2 < p.a:
        return 1
    if 2 * L.a > 3 * N:
        return 2
    if 10 * (A - p / 2 + (p - h) / 2).b <= N:
        return 3
    v = (A, L / 2 + h / 4, L / 2 - h / 4)
    rho = frac(1, 4)
    r = root(frac(7, 4) - L)
    for j, w in enumerate(v):
        y = 2 - L + rho * ((1 if j == 0 else frac(3, 2)) - 2 * w)
        if y.b < (r * root(1 + sq(rho) - 2 * rho * w)).a:
            return 5
    return 0


def low(t, s, case):
    """Section 4. t = L - 1, s = alpha - 1."""
    if t.a * 5 > N or s.a * 1000 > 155 * N or 1024 * (t.b + s.b) <= N:
        return 1
    # Subdivide large initial boxes before using denominators.
    if 4 * t.b > N or s.b * 5 > N:
        return 0
    L = t + 1
    r = root(frac(3, 4) - t)
    a = s + 1
    B = (1 - t) / a
    if B.b < r.a:
        return 3
    # Formulas (7)-(8). All selected one-sided bounds are used
    # in their safe directions in inequality (11).
    q = (a - root(4 - 3 * sq(a))) / 2
    ai = a - q
    bm = (B - root(4 * sq(r) - 3 * sq(B))) / 2
    bl = B - bm
    C = 1 - t - a * r
    if ai.a <= 0 or bl.a <= 0:
        return 0
    al = lower(q.high(), (C / bl).high())
    bi = lower(bm.high(), (C / ai).high())
    p = 2 * (2 * L - root(7 - 3 * sq(L))) / 7
    if p.b > N // 3:
        return 0
    am = q.high()
    if case == 2:
        # Additional projection bounds (9).
        T = root(1 - 3 * sq(p) / 4)
        am = lower(am, ((2 * a - 1) * p / (T - p / 2)).high())
        eta = (root(frac(97, 100)) - frac(3, 10)) / 2
        nu = root(3) * p / 2
        ratio = (2 * a - 1) * nu / (T * root(1 - sq(eta)) - eta * nu)
        am = lower(am, upper(frac(1, 5).high(), ratio.high()))
    z = p * root(3 / (3 - sq(L))) / 2
    M = root(8 * (3 - sq(L)) / (1 - sq(z)))
    lam = 1
    left = 3 * ai * bl
    right = (M * lam - bl + bi) * am + (M - ai + al) * bm + 3 * al * bi + M * root(frac(3, 8)) * z
    return 4 if left.a > right.b else 0


def common(t, b, case):
    """Common supporting plane, section 7. Here rho, k, l are f, kappa, g."""
    u = root(1 - 3 * sq(t) / 4) - t / 2
    a = root(1 - 3 * sq(b) / 4) - b / 2
    mu = u * a - t * b
    nu = u * a + u * b + t * a
    rho = (1 + mu + nu) / 3
    k = nu - mu
    l = (1 + k - mu) / 3
    delta = frac(1, 2)
    # F is in the C cone and the first ray at P reaches length delta.
    if (mu.b < 0 or 2 * a.b < (mu + nu).a or 2 * b.b < (nu - 2 * mu).a
            or b.b < (delta * k).a or a.b < (delta * nu).a):
        return 2
    if (2 * (1 - delta * (u + t)) * t).b < (delta * (u - t) * (1 + u + t / 2) * frac(4, 3)).a:
        return 3
    H = (u + t) * (2 * u + t) * (u + 2 * t) / 8
    J = (a + b) * (2 * a + b) * (a + 2 * b) / 8
    if 27 * sq(root(H) + root(J)).a > 40 * N:
        return 4
    if min(mu.a, nu.a, k.a, l.a, rho.a) <= 0:
        return 0
    # The clipped volume in (15) needs a lower bound for omega.
    off = lower(b.low(), lower((k * a / mu).low(), (l * a / rho).low()))
    v = sq(u) * u / (mu * nu * rho) - sq(off) * off / (mu * k * l)
    if v.b * 40 < 27 * N:
        return 5
    return 0


def check(f, case):
    todo = [(0, 0, 2 * N if f == tri else N, 0)]
    depth = nodes = 0
    calls = [0] * 6
    while todo:
        i, j, h, k = todo.pop()
        nodes += 1
        depth = max(depth, k)
        why = f(I(i, i + h), I(j, j + h), case)
        if why:
            calls[why] += 1
            continue
        if h <= 2 or nodes > 1000000:
            raise RuntimeError((f.__name__, case, nodes, k, i, j, h, N))
        h //= 2
        for u, v in product((0, h), repeat=2):
            todo.append((i + u, j + v, h, k + 1))
    print(f.__name__, case, 'nodes', nodes, 'depth', depth, 'reasons', *calls[1:])


if __name__ == '__main__':
    for f in (tri, low, common):
        check(f, 2)
    print('PASS')
