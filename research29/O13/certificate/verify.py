from math import gcd

"""Compute certificates in a local temporary directory, fail on any unresolved case."""
from pathlib import Path
from subprocess import run, PIPE
import tempfile
from io import StringIO
from orbit import *
from geometry import *
from sat import check as grid, test, cone_network
from fractions import Fraction
from collections import Counter


def parse(stream):
    for s in stream:
        name, a, n, m = s.split()
        tables = [tuple(map(int, next(stream).split())) for _ in range(int(n))]
        for j in range(int(m)):
            k, *V = map(int, next(stream).split())
            assert k * 9 == len(V)
            yield name, int(a), tables, [tuple(V[9 * i : 9 * i + 9]) for i in range(k)]


def shrink(v):
    return tuple(x // gcd(*v) for x in v)


def branch(r, i, j):
    s = tuple(x + y for x, y in zip(r[i], r[j]))
    v = [q for k, q in enumerate(r) if k != i and k != j]
    return [v + [s], v + [s, r[i]], v + [s, r[j]]]


def ordered(r):
    for p in product(range(len(r)), repeat=len(r)):
        if len(set(p)) != max(p) + 1:
            continue
        yield [
            tuple(sum(x[k] for x, i in zip(r, p) if i >= j) for k in range(9))
            for j in range(max(p) + 1)
        ]


def cut(name, r):
    if name.startswith("a"):
        u = [t for t in r if not t[2]]
        other = [t for t in r if t[2]]
        for v in ordered(u):
            yield v + other
    elif name.startswith("o"):
        i = next((k for k, t in enumerate(r) if t[2]), 0)
        j = next(
            (k for k, t in enumerate(r) if t[-1] and not t[-3:] == (-1, 0, -1)),
            len(r) - 1,
        )
        if j == i:
            j = len(r) - 1
        if j == i:
            i = 0
        yield from branch(r, i, j)
    else:
        yield r


HERE = Path(__file__).resolve().parent


def report(a, d):
    print(a, len(d), sum(len(w) for _, _, w, _ in d), flush=True)


def screen(exe, d, l, cap):
    def f(L):
        buffer = StringIO()
        for n, a, w, r in L:
            print(n, a, len(w), 1, file=buffer)
            for s in w:
                print(*s, file=buffer)
            print(len(r), *(z for v in r for z in v), file=buffer)
        p = run(
            [exe, str(d), str(l), str(cap)],
            input=buffer.getvalue(),
            text=True,
            check=True,
            stdout=PIPE,
        )
        Q = list(parse(StringIO(p.stdout)))
        report(f"  d={d}, cut={l}, nodes={cap}", Q)
        return Q

    return f


def flat(name, a, T, R):
    V = [(bits(x), bits(y), bits(z)) for x, y, z in T]
    return [
        (name + str(i), a, V, [tuple(x for v in r for x in v) for r in shp])
        for i, shp in enumerate(R)
    ]


def refine(L, f):
    V = [
        (n + "_" + str(i), a, w, [shrink(v) for v in u])
        for n, a, w, r in L
        for i, u in enumerate(f(n, r))
    ]
    report("  subdivision", V)
    return V


def second(n, r):
    if len(r) < 3:
        yield r
        return
    for v in branch(r, len(r) - 3, len(r) - 1):
        yield from branch(v, len(v) - 2, len(v) - 1)


def ordinary_gap(exe):
    assert check((8, 3, 2)) == [((1, 8, 8), (1, 3, 2)), ((4, 0, 8), (4, 0, 2))]
    for name, a, T, R in [
        ("a", 2, ordinary(2), alladj()),
        ("o", -1, ordinary(-1), allopp()),
        ("e", 0, tables((8, 3, 2)), alleq()),
    ]:
        W = flat(name, a, T, R)
        report(name, W)
        for i, cutoff in enumerate([35, 55, 60]):
            if i == 1:
                W = refine(W, cut)
            if i == 2:
                W = refine(W, second)
            W = screen(exe, 1, 100, 50)(W)
            W = screen(exe, 2, 120 if i < 2 else 135, cutoff)(W)
            if not W:
                break
        if W:
            raise RuntimeError([(n, len(w), r) for n, _, w, r in W])


def edge_gap(exe):
    T = list(tables((8, 3, 2)))
    W = []
    for m in range(3):
        W += flat("line" + str(m) + "-", 0, T, line(m))
    report("edge", W)
    for d, l, c in [(1, 100, 48), (2, 105, 44), (3, 125, 58)]:
        W = screen(exe, d, l, c)(W)
    W = refine(W, lambda n, r: branch(r, 0, 1) if len(r) == 2 else [r])
    for d, l, c in [(3, 132, 100), (4, 150, 200)]:
        W = screen(exe, d, l, c)(W)
    for name, a, w, R in W:
        if len(R) == 1:
            assert R[0][::3] == (0, 3, 2)
            rows = grid(R, 4, Fraction(13, 3))
        else:
            rows = cone_network(R, 4, 120)
        for backend in ("cadical195", "glucose4"):
            for S in w:
                if test(rows, S, backend, 0) is not False:
                    raise RuntimeError((name, S, backend))
            print(name, len(rows), backend, len(w), "UNSAT", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    with tempfile.TemporaryDirectory(dir=HERE) as d:
        solver = Path(d) / "screen"
        run(
            ["c++", "-std=c++17", "-O3", str(HERE / "screen.cpp"), "-o", str(solver)],
            check=True,
        )
        ordinary_gap(solver)
        edge_gap(solver)
    print("O13 8+3+2 cosets OK")
