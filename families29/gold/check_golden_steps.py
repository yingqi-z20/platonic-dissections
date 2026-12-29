"""Actual digital steps and exact rounding bounds, with integer arithmetic.

Run with two arguments, e.g. check_golden_steps.py I 4 or ... D5 2.
D5 appends one base-five digit to the indicated number of binary digits.
"""

from itertools import product
from functools import cmp_to_key
from math import prod
from check_d import Z, zero, lam, r
import sys


def build(kind, digits):
    assert kind in ("D", "I", "D5") and digits >= 1
    b = [2] * digits + ([5] if kind == "D5" else [])
    # The physical slopes multiplied by 5.  No divisions in the quadratic ring.
    tau = lam if kind == "I" else Z(5) * r
    M, h, e = [1], [0], [tau]
    for j in range(1, len(b)):
        prev = M[-1] * b[j - 1]
        s = prev * (5 if kind == "D5" else 1)
        limit = Z(100000 * 512 ** (len(b) - 1 - j))
        # The even subsequence of the continued-fraction errors is geometric.
        # Find the first power small enough by squaring, then binary lifting.
        err = Z(s) * tau
        powers = [r * r]
        while (err * powers[-1] * limit - Z(5)).sign() > 0:
            powers.append(powers[-1] * powers[-1])
        for v in reversed(powers):
            if (err * v * limit - Z(5)).sign() > 0:
                err = err * v
        err = err * powers[0]
        assert err.sign() > 0 and (limit * err - Z(5)).sign() <= 0
        M.append(err.b // tau.b)
        h.append((M[-1] * tau.a - err.a) // 5)
        assert M[-1] % s == h[-1] % s == 0
        e.append(err)
        assert h[-1] * 2 < M[-1] and sum(h) < M[-1]
        assert M[-1] % prev == h[-1] % prev == 0
        assert M[-1] > 100 * sum(M[:-1])
        assert (err - Z(4) * sum(e[1:-1], zero)).sign() > 0
        assert err == Z(M[j]) * tau - Z(5 * h[j])
    assert (Z(10000) * sum(e[1:], zero) - Z(5)).sign() < 0
    if kind == "D5":
        assert 23 * M[-1] <= 100 * h[-1] <= 24 * M[-1]
        assert all(t % 5 == 0 for t in M[1:])
    return b, M, h, e


def offsets(b):
    if b == 2:
        return (-1, 0, 1, 2)
    return range(85)


def bound(kind, digits, verbose):
    b, M, h, e = build(kind, digits)
    L = sum((d - 1) * m for d, m in zip(b, M))
    P = M[-1] * b[-1]
    assert L < P and L % 2
    if kind == "D5":
        assert L % 5 == 1
    if verbose:
        if P.bit_length() < 12600:
            print("radices", b, "\nM", M, "\nh", h, "\nP", P)
        else:
            print("radices", b, "\nM, h and P in hexadecimal")
            print(list(map(hex, M)), list(map(hex, h)), hex(P))
    # Enclose all actual displacements, not only the main digits.
    limits = [(0, 1)] + [offsets(d) for d in b[1:]]
    if prod(map(len, limits)) > 100000:
        # For large optional calls use interval arithmetic instead of enumeration.
        lo = zero
        hi = zero
        for j in range(len(b)):
            assert (e[j] - lo).sign() > 0
            if j > 0:
                assert M[j] > sum(M[:j])
            lo = lo - Z(min(limits[j])) * e[j]
            hi = hi + Z(max(limits[j])) * e[j]
        assert (Z(2) * hi - Z(5)).sign() < 0
        print(kind, digits, "bits(P)", P.bit_length(), "all offset intervals bounded")
        return
    E = set()
    for delta in product(*limits):
        if next((d for d in reversed(delta) if d), 0) <= 0:
            continue
        x = sum(a * m for a, m in zip(delta, M))
        d = sum(a * t for a, t in zip(delta, h))
        err = sum((Z(a) * v for a, v in zip(delta, e)), zero)
        assert err == Z(x) * e[0] - Z(5 * d)
        assert x > 0 and err.sign() > 0 and (Z(5) - Z(2) * err).sign() > 0
        assert err not in E
        E.add(err)
    # delta is the fractional distance to the supporting plane, in fifths of
    # a lattice step.  The direct rule changes exactly at 5 - err.
    cuts = sorted((Z(5) - v for v in E), key=cmp_to_key(lambda x, y: (x - y).sign()))
    prev = zero
    for i, c in enumerate(cuts):
        assert (c - prev).sign() > 0 and (Z(2) * c - Z(5)).sign() > 0
        # The additional displacement's error never triggers a second correction.
        assert (c + cuts[0] - Z(5)).sign() > 0
        prev = c
    print(
        kind, digits, "bits(P)", P.bit_length(), "exact rounding intervals", len(E) + 1
    )


def main():
    assert __debug__
    if len(sys.argv) > 1:
        return bound(sys.argv[1], int(sys.argv[2]), True)
    for kind in ["D", "I", "D5"]:
        for j in ([1, 2, 3, 4, 10] if kind == "D5" else [3, 4, 5, 6, 10]):
            bound(kind, j, False)


if __name__ == "__main__":
    main()
