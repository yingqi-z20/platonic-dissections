"""Replay the H=F proof, generating all intermediate inputs in an empty directory."""

from time import monotonic
from tempfile import TemporaryDirectory
from pathlib import Path
from subprocess import run
from contour import create
from wide import make, D
from preface import prepare
from passes import rec, one, prams


def replay(tmp):
    t0 = monotonic()
    create(tmp)
    for k, n in zip((2, 3, 4, 6, -6, 8), (25, 4, 307, 82, 885, 360), strict=True):
        assert len((tmp / f"max{k}.txt").read_text().splitlines()) == n
    run(
        ["c++", "-O3", "-std=c++17", D / "matrix.cpp", "-o", tmp / "matrix"], check=True
    )
    src = tmp / "inter.txt"
    with src.open("w") as f:
        run(
            [tmp / "matrix", *(f"max{k}.txt" for k in (6, 4, 3))],
            stdout=f,
            cwd=tmp,
            check=True,
        )
    assert len(src.read_text().splitlines()) == 14560
    make(tmp, ["gate", "branch", "deeper", "clip"])
    prepare(tmp, src)
    before = [
        list(map(int, x.split())) for x in (tmp / "rA.in").read_text().splitlines()
    ]
    assert len(before) == 7504
    last, count, pairs = -1, 0, 0
    with (tmp / "rB.in").open() as f:
        for row in f:
            i, k, Y, W = rec(row)
            assert last < i and before[i] == Y and 0 <= W[0] <= W[-1] < 14560
            count += 1
            last = i
            pairs += len(W)
    assert (count, pairs) == (4041, 6916079)
    for j, q in enumerate(prams):
        left = one(tmp, j, q, t0)
        assert left == [28653, 6265, 2481, 2016, 0][j]
        if not left:
            break
    assert left == 0
    print("H=48 finished", round(monotonic() - t0, 3))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable Python assertions")
    with TemporaryDirectory(dir=D) as name:
        replay(Path(name))
