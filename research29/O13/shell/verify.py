from export import save, types
from terminal import unpack, visit, D
from tempfile import TemporaryDirectory
from subprocess import run, PIPE
from pathlib import Path
from time import monotonic
import sys


def inspect(k, m, exe, tmp):
    t = monotonic()
    f = tmp / "sample.in"
    with f.open("w") as out:
        save(m, k, out)
    with f.open() as inp:
        p = run([exe], stdin=inp, stdout=PIPE, stderr=PIPE, text=True, check=True)
    L = [tuple(map(int, line.split())) for line in p.stdout.splitlines()]
    assert [r[:6] for r in L] == [a for a in types(k, 0) if sum(x > 0 for x in a) == m]
    C, N, G, Z = (sum(r[j] for r in L) for j in range(6, 10))
    U = [unpack(s) for s in p.stderr.splitlines()]
    assert len(U) == Z
    print(
        "k",
        k,
        "m",
        m,
        "sizes",
        len(L),
        "stars",
        C,
        "nodes",
        N,
        "candidates",
        G,
        "pass",
        Z,
        "distinct",
        len(set(U)),
        round(monotonic() - t, 3),
        flush=True,
    )
    if U:
        J = set()
        for A in set(U):
            assert sum(map(len, A)) == k and sum(bool(z) for z in A) == m
            y, n = visit(A, 3, 1)
            if y is not False:
                raise ValueError((A, y, n))
            J.add(n)
        print("second perturbation all empty", sorted(J), flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable asserts")
    with TemporaryDirectory(dir=D) as path:
        tmp = Path(path)
        exe = tmp / "local"
        run(
            ["c++", "-O3", "-std=c++17", str(D / "local.cpp"), "-o", str(exe)],
            check=True,
        )
        for k in map(int, sys.argv[1:] or [13, 17]):
            if k not in (13,17): raise ValueError("This replay covers 13 and 17 only.")
            for m in [6, 5, 4]:
                inspect(k, m, exe, tmp)
