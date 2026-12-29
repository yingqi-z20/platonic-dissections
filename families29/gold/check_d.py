"""Checks for the two flag charts and the digit construction. Only Python stdlib."""

from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "golden"))
from verify import Z, zero, one, p, q, dot, neg, D, cross

two = Z(2)
a = p * p
lam = p + q
r = q * q * q


def mul(x, v):
    return tuple(x * t for t in v)


def coords(base, v):
    return tuple(dot(v, t) for t in base)


def determinant(E):
    return dot(E[0], cross(*E[1:]))


def expand(base, v):
    return tuple(dot(v, t) for t in zip(*base))


def irrational_part(base, v):
    # Cramer's rule, multiplying every coordinate by the same rational norm
    d = determinant(base)
    conjugate = Z(d.a + d.b, -d.b)
    assert (d * conjugate).b == 0
    return tuple(
        (conjugate * determinant(base[:i] + (v,) + base[i + 1 :])).b for i in range(3)
    )


def check_charts():
    assert a * q == p and p * q == one and lam * lam == Z(5)
    assert lam - two == r and r * (Z(4) + r) == one
    assert len(D) == 20

    def permute(v, indices):
        return tuple(v[i] for i in indices)

    def check_side(base, raw, desired, scale):
        for v, data in zip(raw, desired):
            assert v in avail
            assert mul(scale, v) == expand(base, data)
        i, j = raw[:2]
        assert (
            cross(
                tuple(Z(x) for x in irrational_part(base, i)),
                tuple(Z(x) for x in irrational_part(base, j)),
            )
            != (zero,) * 3
        )
        for i, j in (raw[:2], raw[2:]):
            for v in base[1:]:
                assert determinant((v, i, j)) != zero

    avail = D
    base = ((p, zero, -q), (zero, q, p), (zero, -q, p))
    assert set(base) <= D
    assert coords(base, (one, zero, zero)) == (p, zero, zero)
    assert coords(base, (zero, one, zero)) == (zero, q, -q)
    assert coords(base, (p, a, -one)) == (two * p, zero, -two * p)
    assert coords(base, (one, zero, p)) == (a * r, a, a)
    assert {v for v in D if not any(irrational_part(base, v))} == set(base) | set(
        map(neg, base)
    )
    aux = ((one, one, -one), (one, -one, -one), neg(base[0]), (-q, -p, zero))
    grid = (
        (q, q, -one),
        (q, -one, q),
        (-one, zero, zero),
        (-q * q, -one - q * q, two * q),
    )
    check_side(base, aux, grid, one)
    assert all(dot(v, (one, zero, p)) == -a * r for v in aux)
    print(
        "D: exact flag, 20 board projections, square and two pairs of auxiliary steps"
    )
    avail = {permute(v, (0, 2, 1)) for v in D}
    core = tuple(permute(v, (1, 0, 2)) for v in base)
    base = ((zero, p, q), (one, -one, one), (-q, zero, p))
    assert set(base + core) <= avail
    assert coords(base, (one, zero, zero)) == (zero, one, -q)
    assert coords(base, (zero, one, zero)) == (p, -one, zero)
    assert coords(base, (a, p, -one)) == (two, zero, -two * p)
    assert coords(base, (q, zero, p)) == (one, lam, lam)
    for v, R in zip(core, ((p, -q, -one), (one, p, q), (zero, zero, two))):
        assert mul(two, v) == expand(base, R)
    diag = expand(base, (one, one, -one))
    assert diag in avail
    assert {v for v in avail if not any(irrational_part(base, v))} == set(base) | set(
        map(neg, base)
    ) | {diag, neg(diag)}
    aux = ((zero, p, -q), (one, one, -one), neg(base[0]), (-p, q, zero))
    grid = ((p, -q, -one), (p, q, -lam), (-two, zero, zero), (-q, -lam, p))
    check_side(base, aux, grid, two)
    assert all(dot(v, (q, zero, p)) == -one for v in aux)
    # extremal bounds at the ends of the outer piece
    assert (Z(10) * (lam + one) - lam * (p + p * p) - one).sign() > 0
    assert (p - q * q) == two * q and p * p - q == two
    print(
        "I: exact inner and outer charts, 20 board projections, square and two pairs of auxiliary steps"
    )


def check_points():
    for M in ((1, 6, 36), (1, 8, 64, 512), (1, 10, 80, 640, 5120)):
        n = 2 ** len(M)
        P, L = 2 * M[-1], sum(M)
        A = {
            dot(tuple(Z(i) for i in bits), tuple(Z(i) for i in M)).a
            for bits in product((0, 1), repeat=len(M))
        }
        E = {x for x in A if x and not x % 2}
        assert (
            len(E) == n // 2 - 1
            and len(A) == n
            and A == E | {L - i for i in E} | {0, L}
        )
        # one orbit unit equals two half orbits
        labels = Counter()
        for pos, d in ((0, 1), (L, -1)):
            labels[pos, 1] += 1
            labels[pos + L * d, -1] += 1
            for t in E:
                for sign in (1, -1):
                    labels[pos + t * d, sign] += 1
        assert labels == Counter(product(A, (1, -1)))
        square = Counter()
        for c, k in [((0, 0), 1), ((L, L), -1)]:
            for j in [0, 1]:
                s = (-1) ** j
                z = list(c)
                z[j] += L * k
                square[c, s] += 1
                square[tuple(z), -s] += 1
                for i in E:
                    z = list(c)
                    z[j] += i * k
                    for sign in (1, -1):
                        square[tuple(z), sign] += 1
        loc = {v for v, sign in square}
        assert len(loc) == 2 * n and square == Counter(product(loc, (1, -1)))
        # Verify possible root exponents, modulo P. At u!=-1 some higher factor must vanish.
        for x in range(P):
            J = [i for i, m in enumerate(M) if x * m % P == P // 2]
            if not J:
                continue
            assert x * L % P
            assert (x == P // 2) == (J == [0])
        print("digit root and label check", M, n, P)


if __name__ == "__main__":
    assert __debug__
    check_charts()
    check_points()
