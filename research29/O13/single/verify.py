"""From-scratch local verification for the one- and two-dimensional cones."""

from generate import cones, base, bits, normray
from satcomp import grid, build, enrich
from sat import test
from tempfile import TemporaryDirectory
from pathlib import Path
from io import StringIO
from subprocess import run, PIPE
from collections import Counter
import sys

D = Path(__file__).resolve().parent


def create(tmp):
    for src in [
        D / "sweep.cpp",
        D.parent / "double" / "reduce.cpp",
        D.parent / "double" / "emit.cpp",
    ]:
        run(
            ["c++", "-std=c++17", "-O3", str(src), "-o", str(tmp / src.stem)],
            check=True,
        )
    S = list(map(lambda z: tuple(map(bits, z)), base()))
    assert len(S) == 31744
    raw = StringIO()
    print("s", 4, len(S), 1, file=raw)
    for t in S:
        print(*t, file=raw)
    print(1, 0, 0, 0, -5, 3, 2, -6, 2, -2, file=raw)
    f = run(
        [str(tmp / "reduce")], input=raw.getvalue(), check=True, text=True, stdout=PIPE
    ).stdout
    (tmp / "red.out").write_text(f)
    stream = StringIO(f)
    n = int(next(stream).split()[2])
    T = [tuple(map(int, next(stream).split())) for _ in range(n)]
    assert n == 13184 and set(T) <= set(S)
    print("tables", len(S), "representatives", n, flush=True)
    return T


def parse(stream):
    for line in stream:
        i, k, *v = map(int, line.split())
        R = [tuple(v[9 * j : 9 * j + 9]) for j in range(k)]
        assert len(v) == 9 * k + 1 + v[9 * k]
        yield i, R, v[9 * k + 1 :]


def sweep(tmp, L, d, c, m, first=False):
    raw = StringIO()
    for i, R, V in L:
        if first:
            print(i, len(R), *sum(R, ()), file=raw)
        else:
            print(i, len(R), *sum(R, ()), len(V), *V, file=raw)
    p = run(
        [str(tmp / "sweep"), str(tmp / "red.out"), str(d), str(c), str(m)]
        + ([] if first else ["0", "1000000", "step"]),
        text=True,
        check=True,
        input=raw.getvalue(),
        stdout=PIPE,
        stderr=PIPE,
    )
    assert len(p.stderr.splitlines()) == len(L)
    result = list(parse(StringIO(p.stdout)))
    print("sweep", d, c, m, len(result), sum(len(V) for _, _, V in result), flush=True)
    return result


def split(L):
    for i, R, V in L:
        if len(R) == 1:
            yield i, R, V
            continue
        assert len(R) == 2
        a, b = R
        c = normray(tuple(x + y for x, y in zip(a, b)))
        for r in [[c], [a, c], [c, b]]:
            yield i, r, V


def finish(tmp, L, T):
    for i, R, V in L:
        for backend in ["cadical195", "glucose4"]:
            todo = V
            if len(R) == 1:
                for d in (3, 4, 6):
                    rows, P = grid(R[0], 4, d)
                    todo = [
                        j
                        for j in todo
                        if test(rows, T[j], backend, 40000, P) is not False
                    ]
                    print(i, backend, "grid", d, len(V), len(todo), flush=True)
                    if not todo:
                        break
            elif len(R) == 2:
                for d, c, cap in [(3, 155, 2000), (4, 178, 10000), (5, 196, 30000)]:
                    rows, p, F = build(tmp / "emit", 4, R, d, c)
                    P = enrich(rows, p, F, R, True)
                    todo = [
                        j
                        for j in todo
                        if test(rows, T[j], backend, cap, P) is not False
                    ]
                    print(i, backend, "general", d, c, len(V), len(todo), flush=True)
                    if not todo:
                        break
            assert not todo, (i, R, todo)


def low(tmp, T):
    source = list(cones())
    assert len(source) == 7504
    L = [(i, R, None) for i, R in enumerate(source) if len(R) <= 2]
    print(
        "regions", len(source), "testing", Counter(len(R) for _, R, _ in L), flush=True
    )
    L = sweep(tmp, L, 1, 120, 100, True)
    L = sweep(tmp, L, 2, 117, 260)
    one = [x for x in L if len(x[1]) == 1]
    two = [x for x in L if len(x[1]) == 2]
    one = sweep(tmp, one, 3, 175, 1500)
    one = sweep(tmp, one, 5, 390, 5000)
    two = sweep(tmp, two, 2, 240, 350)
    two = sweep(tmp, two, 3, 155, 800)
    two = sweep(tmp, list(split(two)), 3, 190, 1350)
    two = sweep(tmp, two, 4, 252, 2300)
    two = sweep(tmp, list(split(two)), 4, 288, 3300)
    pts = sweep(tmp, [x for x in two if len(x[1]) == 1], 7, 528, 3500)
    lines = [x for x in two if len(x[1]) == 2]
    print(
        "to SAT",
        sum(len(v) for i, r, v in one + pts),
        sum(len(v) for i, r, v in lines),
        flush=True,
    )
    finish(tmp, one + pts + lines, T)
    print("O13 6+4+3 single-source cones, at most two rays OK", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions")
    with TemporaryDirectory(dir=D) as t:
        tmp = Path(t)
        low(tmp, create(tmp))
