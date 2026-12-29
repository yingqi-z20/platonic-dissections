"""Arbitrary pairs in 8 + 3 + 2 with the two large groups cosets."""

from base import tables4, ordinary4, D
from pilot import start
from verify import screen, report, refine, cut, branch, check, classes
from tempfile import TemporaryDirectory
from subprocess import run
from itertools import combinations
from pathlib import Path
from time import monotonic


def proof(exe):
    axes = [-3, -2, -1, 1, 2, 3]
    assert set(classes(2)) == {(a,) for a in axes} | set(combinations(axes, 2))
    assert check((8, 3, 2)) == [((1, 8, 8), (1, 3, 2)), ((4, 0, 8), (4, 0, 2))]
    assert len(list(tables4())) == 43776
    for t in ("e", "o", "a", "l"):
        L = start(t)
        report(t, L)
        for d, a, c in [(0, 100, 1), (1, 100, 17), (2, 132, 37)]:
            L = screen(exe, d, a, c)(L)
            if not L:
                break
        if L and t in ("a", "l"):
            L = refine(L, cut if t == "a" else lambda n, r: branch(r, 0, 1))
            for d, l, m in [(1, 100, 25), (2, 120, 61), (3, 150, 140)]:
                L = screen(exe, d, l, m)(L)
                if not L:
                    break
        assert not L


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    t = monotonic()
    with TemporaryDirectory(dir=D) as tmp:
        exe = Path(tmp) / "screen"
        run(
            [
                "c++",
                "-O3",
                "-std=c++17",
                "-fsanitize=undefined",
                "-fno-sanitize-recover=all",
                str(D / "screen.cpp"),
                "-o",
                str(exe),
            ],
            check=True,
        )
        proof(exe)
    print("additional orders in the pair excluded", round(monotonic() - t, 2))
