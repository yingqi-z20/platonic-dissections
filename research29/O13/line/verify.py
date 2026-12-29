"""Exhaust the 6+4+3 placements collinear along any edge."""

from pathlib import Path
from subprocess import run, PIPE
from io import StringIO
from tempfile import TemporaryDirectory
import sys, time

D = Path(__file__).resolve().parent
C = D.parent / "certificate"
sys.path.insert(0, str(C))
from geometry import tables, bits, line
from sat import F, check, test

sys.path.insert(0, str(D))
from net import build
from model import solve as split_test


def exe(args, data):
    return run(args, check=True, input=data, text=True, stdout=PIPE).stdout


def put(A):
    return "".join(" ".join(map(str, a)) + "\n" for a in A)


def records(blocks):
    data = StringIO()
    for name, W, R in blocks:
        print(name, 0, len(W), 1, file=data)
        data.write(put(W))
        print(len(R), *(x for v in R for x in v), file=data)
    return data.getvalue()


def parse(text):
    stream = StringIO(text)
    for s in stream:
        name, a, n, m = s.split()
        assert (a, m) == ("0", "1")
        W = [tuple(map(int, next(stream).split())) for _ in range(int(n))]
        k, *V = map(int, next(stream).split())
        assert k in (1, 2) and len(V) == 9 * k
        yield name, W, [tuple(V[9 * i : 9 * i + 9]) for i in range(k)]


def initial():
    data = [tuple(map(bits, t)) for t in tables((6, 4, 3))]
    assert len(data) == 47616
    with TemporaryDirectory(dir=D) as tmp:
        path = Path(tmp)
        for f in [D / "reduce.cpp", C / "screen.cpp"]:
            run(
                ["c++", "-std=c++17", "-O3", str(f), "-o", str(path / f.stem)],
                check=True,
            )
        out = exe([str(path / "reduce")], put(data))
        W = [tuple(map(int, s.split())) for s in out.splitlines()]
        assert W and set(W) <= set(data)
        print("Tables", len(data), "Representatives", len(W), flush=True)
        jobs = [
            (f"L{i}_{j}", W, [tuple(sum(t, ())) for t in r])
            for i in range(3)
            for j, r in enumerate(line(i, ((0, 1), (1, 3), (1, 2), (2, 3), (1, 1))))
        ]
        for d, cut, cap in [(1, 100, 15), (2, 110, 40), (3, 140, 80), (4, 155, 200)]:
            jobs = list(
                parse(
                    exe(
                        [str(path / "screen"), str(d), str(cut), str(cap)],
                        records(jobs),
                    )
                )
            )
            print(d, cut, cap, "Remaining", sum(len(w) for _, w, _ in jobs), flush=True)
        return jobs


def decide(jobs, backend):
    for name, W, R in jobs:
        stages = (
            [(3, 130, 350), (4, 160, 800), (5, 180, 2000), (6, 255, 0)]
            if len(R) == 2
            else [(4, 0, 300), (6, 0, 5000), (9, 0, 0)]
        )
        compact = backend == "glucose4" and name.startswith("L2_") and len(R) == 2
        if compact:
            stages = stages[:-1] + [(6, 220, 8000), (6, 255, 20000), (6, 245, 30000)]
        for d, c, limit in stages:
            if not W:
                break
            if len(R) == 1:
                rows = check(R, d, F(13, max(R[0])))
                formula = None
            else:
                rows, M, P = build(R, d, c)
                formula = (M.n, M.cnf)
            before = len(W)
            if compact and d == 6:
                W = [
                    s for s in W if split_test(rows, M, s, limit, backend) is not False
                ]
            else:
                W = [
                    s for s in W if test(rows, s, backend, limit, formula) is not False
                ]
            print(
                name,
                backend,
                d,
                c,
                len(rows),
                before,
                len(W),
                round(time.monotonic() - t, 1),
                flush=True,
            )
        assert not W, (name, W)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    t = time.monotonic()
    jobs = initial()
    for backend in ("cadical195", "glucose4"):
        decide(jobs, backend)
    print("O13 6+4+3 edge-collinear cosets OK")
