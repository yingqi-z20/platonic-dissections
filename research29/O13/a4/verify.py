"""Tetrahedral subgroup, all three-position tables. No coset assumption."""

from build import D, build, compile_gates
from low import low, basis, show
from high import edge
from vertex import coeff6
from faces import load, forms_file
from dual import prepare
from hsat import check
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import run, PIPE
import time
from collections import Counter


def invoke(tmp, args, src, dst):
    with open(tmp / dst, "w") as out:
        p = run(
            [str(tmp / args[0]), *map(str, args[1:])],
            cwd=tmp,
            check=True,
            stdin=open(tmp / src) if src else None,
            stdout=out,
            stderr=PIPE,
            text=True,
        )
    n = len((tmp / dst).read_text().splitlines())
    print(*args, dst, n, p.stderr.splitlines()[-1], flush=True)
    return n


def setup(tmp):
    for name in ["inventory", "sub"]:
        run(
            [
                "c++",
                "-O2",
                "-std=c++17",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=all",
                str(D / f"{name}.cpp"),
                "-o",
                str(tmp / name),
            ],
            check=True,
        )
    build(tmp)
    assert invoke(tmp, ["inventory"], None, "inventory.txt") == 510
    W = list(load(open(tmp / "inventory.txt")))
    with open(tmp / "face.in", "w") as f:
        forms_file(open(tmp / "inventory.txt"), f)
    invoke(tmp, ["sub"], "face.in", "face.out")
    seen = sorted(set(int(s.split()[0]) for s in open(tmp / "face.out")))
    assert len(seen) == 351
    with open(tmp / "six.in", "w") as f:
        for i in seen:
            P = list(coeff6(W[i][2]))
            print(i, len(P), file=f)
            for Z in P:
                print(len(Z), *(a for u, c in Z for a in (c,) + u), file=f)
    invoke(tmp, ["sub", "face.out"], "six.in", "vertex.out")
    V = list(basis(open(tmp / "vertex.out")))
    assert len(set(i for i, R in V)) == 231
    high = [i for i, R in V if len(R) > 2]
    assert all(W[i][1] == (6, 4, 3) for i in high)
    print("high", len(high), len(set(high)), Counter(W[i][1] for i, R in V), flush=True)
    return W, high


def first(tmp, W, high):
    with open(tmp / "small.in", "w") as f:
        show(low(open(tmp / "vertex.out")), f)
    invoke(tmp, ["trial", "inventory.txt", 2, 130, 40], "small.in", "small.out")
    check(open(tmp / "small.out"), W)
    with open(tmp / "edge.in", "w") as f:
        show(((i, 0, 0, R) for i in high for R in edge()), f)
    invoke(tmp, ["trial", "inventory.txt", 1, 100, 24], "edge.in", "edge1.out")
    assert (
        invoke(tmp, ["trial", "inventory.txt", 2, 145, 80], "edge1.out", "edge2.out")
        == 0
    )
    for c in (-1, 2):
        prepare(W, c, open(tmp / "vertex.out"), tmp)
        src = f"dual{c}.in"
        for d, s, b in [(1, 120, 20), (2, 140, 45), (3, 170, 150)]:
            out = f"d{c}.{d}"
            n = invoke(tmp, ["trial", f"in{c}.txt", d, s, b], src, out)
            if not n:
                break
            src = out
        assert not n
    print("A4 three shifts, low dimensions and all edge/dual cases OK", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    start = time.monotonic()
    with TemporaryDirectory(dir=D) as f:
        t = Path(f)
        first(t, *setup(t))
    print("seconds", round(time.monotonic() - start, 2), flush=True)
