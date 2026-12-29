from deepen import *
from math import gcd


def branch(r, i, j):
    s = tuple(x + y for x, y in zip(r[i], r[j]))
    s = tuple(x // gcd(*s) for x in s)
    v = [q for k, q in enumerate(r) if k != i and k != j]
    return [v + [s], v + [s, r[i]], v + [s, r[j]]]


def first(r):
    if len(r) < 2:
        yield r
        return
    i = next((k for k, t in enumerate(r) if t[2]), 0)
    j = next(
        (k for k, t in enumerate(r) if t[-1] and not t[-3:] == (-1, 0, -1)), len(r) - 1
    )
    if j == i:
        j = len(r) - 1
    if j == i:
        i = 0
    assert i != j
    yield from branch(r, i, j)


def second(r):
    if len(r) < 3:
        yield r
        return
    for v in branch(r, len(r) - 3, len(r) - 1):
        yield from branch(v, len(v) - 2, len(v) - 1)


def subdivide(L, f):
    for n, a, T, r in L:
        for j, V in enumerate(f(r)):
            yield n + "_" + str(j), a, T, V


def refine_o(L, exe, record=None):
    for i, f in enumerate((first, second)):
        L = deep(
            subdivide(L, f),
            exe,
            [(1, 100, 24, False), (2, 135, 60, False)],
            record + str(i) if record else None,
        )
        if not L:
            break
    if L:
        L = deep(L, exe, [(3, 168, 120, False)], record)
    return L


if __name__ == "__main__":
    L = list(parse(open("o2.out")))
    L = refine_o(L, D.parent / "duo" / "screen", "p")
    print("end", sum(len(T) for n, a, T, R in L))
