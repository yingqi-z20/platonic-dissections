"""Independent finite group and shape checks, on symbolic Z^6 coordinates."""

from itertools import product
from collections import defaultdict, Counter


def act(g, i):
    return (1 if i > 0 else -1) * g[abs(i) - 1]


def mul(g, h):
    return tuple(act(g, i) for i in h)


def inv(g):
    return tuple(
        next(i for i in [-3, -2, -1, 1, 2, 3] if act(g, i) == j) for j in (1, 2, 3)
    )


K = {
    tuple(signs[j] * ((j + i) % 3 + 1) for j in range(3))
    for i in range(3)
    for signs in product((-1, 1), repeat=3)
    if signs[0] * signs[1] * signs[2] == 1
}


def S(j):
    return {g for g in K if g[j] > 0}


def ray(g):
    _, a, b = inv(g)
    i = abs(a) - 1
    assert abs(b) - 1 == (i + 1) % 3
    return (1 if a > 0 else -1) * (2 * ((i - 1) % 3) + 1 + (a * b < 0))


G = {ray(g): g for g in K}


def point(*axes):
    v = [0] * 6
    for i in axes:
        v[abs(i) - 1] += 1 if i > 0 else -1
    return tuple(v)


def add(a, b, t=1):
    return tuple(i + t * j for i, j in zip(a, b))


def blocks(seed, steps):
    z = defaultdict(Counter)
    for u, i in seed:
        h = G[i]
        for j, R in steps:
            q = add(u, point(i), j)
            z[q].update(mul(g, h) for g in R)
    assert all(row == Counter(K) for row in z.values())
    return set(z)


def layers(z):
    # First motif on the outer icosahedron board. For each B coordinate
    # split occupied points by thickness A and normalize the transverse pair.
    B = defaultdict(lambda: defaultdict(set))
    for t, w, x, b, i, j in z:
        assert i == j == t * w == 0
        B[b][x].add((t, w))
    for b, Z in B.items():
        centres = {x for x, r in Z.items() if (0, 0) in r}
        if b == 0:
            assert centres == set(Z) == {-1, 1}
        elif abs(b) == 1:
            assert centres == {0}
        else:
            assert not centres and set(Z) <= {-1, 1}


def odd(n, E):
    ops = [(0, S(1)), (1, S(2)), (-1, S(2))] + [(i, K) for i in E]
    assert sum(len(s) for i, s in ops) == 6 * n
    for i in range(1, 7):
        z = blocks([(point(), i), (point(), -i)], ops)
        assert z == {add(point(), point(i), k) for k in range(-n // 2 + 1, n // 2 + 1)}
    for i in range(3):
        X, Y = 1 + 2 * i, 2 + 2 * i
        A, B = 1 + 2 * ((i + 1) % 3), 2 + 2 * ((i + 1) % 3)
        L = [(point(t), j) for t in [A, -A, B, -B] for j in (X, -Y)]
        L.extend(
            (point(s, t), j)
            for s in (X, -X, Y, -Y)
            for t, j in [(A, -B), (-A, -B), (B, -A), (-B, -A)]
        )
        z = blocks(L, ops)
        assert len(z) == 12 * n
        if i == 0:
            layers(z)
        else:
            assert all(p[0] == p[1] == 0 for p in z) or all(p[2] == 0 for p in z)


def even(n):
    r = n // 2
    E = [i for i in range(1 - r, r + 1) if i != 0 and i % 2 == 0]
    ops = [(0, S(0)), (1, K - S(0))] + [(i, K) for i in E]
    assert sum(len(s) for i, s in ops) == 6 * n
    for i in range(1, 7):
        z = blocks([(point(), i), (point(i), -i)], ops)
        assert z == {add(point(), point(i), k) for k in range(1 - r, r + 1)}
    for i in range(3):
        X, Y = 1 + 2 * i, 2 + 2 * i
        z = blocks(
            [(point(), X), (point(), Y), (point(X, Y), -X), (point(X, Y), -Y)], ops
        )
        assert len(z) == 2 * n


def main():
    assert __debug__
    assert len(K) == len(G) == 12
    assert {mul(a, b) for a in K for b in K} == K
    for r in range(2, 9):
        for signs in product((-1, 1), repeat=r - 1):
            odd(2 * r + 1, [s * j for j, s in enumerate(signs, 2)])
    for r in range(3, 30):
        even(2 * r)
    print(
        "OK: 12 rotations, 254 signed odd profiles, 27 even profiles, all six axes, all three cyclic images"
    )


if __name__ == "__main__":
    main()
