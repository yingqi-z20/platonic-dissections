from vertex import D, sys, run
from refine import rounds
from math import gcd
from fractions import Fraction as R
from itertools import combinations
from io import StringIO
from subprocess import PIPE
from collections import Counter


def ray(rows, J):
    A = [[R(r[j]) for j in J] for r in rows]
    piv = []
    s = 0
    for i in range(len(J)):
        k = next((j for j in range(s, len(A)) if A[j][i]), None)
        if k is None:
            continue
        A[k], A[s] = A[s], A[k]
        z = A[s][i]
        A[s] = [a / z for a in A[s]]
        for j, r in enumerate(A):
            if j != s and r[i]:
                A[j] = [a - r[i] * b for a, b in zip(r, A[s], strict=True)]
        piv.append(i)
        s += 1
    if s + 1 != len(J):
        return
    i = (set(range(len(J))) - set(piv)).pop()
    x = [R(1)] * len(J)
    for j, k in enumerate(piv):
        x[k] = -A[j][i]
    if min(x) <= 0:
        return
    factor = 1
    for a in x:
        factor *= a.denominator
    v = [int(a * factor) for a in x]
    assert all(sum(v[i] * r[j] for i, j in enumerate(J)) == 0 for r in rows)
    return v


def cut(points, eq):
    k = len(points)
    proj = [tuple(u[i] - u[i % 3] for i in range(3, 9)) for u in points]
    rows = [[sum(x * y for x, y in zip(e, u, strict=True)) for u in proj] for e in eq]
    loc = set()
    out = []
    for s in range(1, min(k, len(rows) + 1) + 1):
        for J in combinations(range(k), s):
            w = ray(rows, J)
            if w is None:
                continue
            loc.update(J)
            a = [
                sum(v * points[j][m] for v, j in zip(w, J, strict=True))
                for m in range(9)
            ]
            g = gcd(*a)
            u = tuple(x // g for x in a)
            if u not in out:
                out.append(u)
    if len(loc) != k:
        return []
    return out


def parse(raw):
    for line in raw.splitlines():
        a = list(map(int, line.split()))
        n, k = a[:2]
        T = [tuple(a[i : i + 9]) for i in range(2, 2 + 9 * k, 9)]
        ids = a[3 + k * 9 :]
        assert len(ids) == a[2 + k * 9]
        yield n, T, ids


def equations(prog, mode, tables):
    s = run(
        [prog, str(mode)],
        input="\n".join(tables) + "\n",
        stdout=PIPE,
        text=True,
        check=True,
    )
    names = {}
    E = {}
    for line in s.stdout.splitlines():
        op, i, k, *rest = line.split()
        X = list(map(int, rest))
        if op == "R":
            assert len(X) == int(k) * 6
            names[i] = [tuple(X[j : j + 6]) for j in range(0, len(X), 6)]
        else:
            assert op == "T"
            E[int(i)] = names[k]
    return E


def handle(tmp, mode, prog):
    tag = f"cx6{mode}a"
    S = (tmp.parent / f"{tag}.in").read_text().splitlines()
    L = list(parse((tmp / f"{tag}5.out").read_text()))
    V = sorted({j for i, q, ids in L for j in ids})
    name = f"d{mode}a"
    tables = [S[j] for j in V]
    (tmp.parent / (name + ".in")).write_text("\n".join(tables) + "\n")
    E = equations(prog, mode, tables)
    out = StringIO()
    for i, Q, ids in L:
        for j in ids:
            x = V.index(j)
            if x not in E:
                continue
            R = cut(Q, E[x])
            if R:
                assert len(R) <= 5 and max(map(abs, sum(R, ()))) <= 60
                print(i, len(R), *sum(R, ()), 1, x, file=out)
    data = out.getvalue()
    print(tag, len(V), "kept", Counter(len(r) for i, r, ids in parse(data)), flush=True)
    (tmp / "affine.out").write_text(data)
    if data:
        rest = rounds(
            tmp,
            name,
            data,
            [(4, 210, 1470), "s", (3, 186, 280), (4, 180, 640), (4, 241, 3190)],
        )
        (tmp / "pair.out").write_text(rest)
        print("after", len(rest.splitlines()), flush=True)


if __name__ == "__main__":
    for mode in map(int, sys.argv[1:] or [0, 1, 2]):
        handle(D / f"q{mode}", mode, D / "jets")
