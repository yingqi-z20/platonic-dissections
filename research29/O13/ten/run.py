from pathlib import Path
from subprocess import run
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "three"))
from vertex import triple
from localize import opposite, adjacent


def lines(a, b, i):
    o = (0, 0, 0)
    v = (a + b, a + b, 0)
    u = (b, b, 0)
    return (u + v + o, v + u + o, v + o + u, v + o + u)[i]


def sources(tmp):
    tmp.mkdir(exist_ok=True)
    triple(tmp)
    for j in range(4):
        a, b, c = lines(1, 0, j), lines(1, 1, j), lines(0, 1, j)
        with (tmp / f"l{j}.txt").open("w") as f:
            for i, r in enumerate([[a, b], [b], [b, c]]):
                print(i, len(r), *sum(r, ()), -1, file=f)
    for key, fn, k in [("a", adjacent, 192), ("o", opposite, 7511)]:
        with (tmp / f"b{key}.txt").open("w") as u, (tmp / f"c{key}.txt").open("w") as v:
            for i, r in enumerate(fn()):
                t = [x[:3] + x[6:] + x[3:6] for x in r]
                print(i, len(r), *sum(t, ()), -1, file=u)
                print(i, len(r), *sum(r, ()), -1, file=v)
            assert i == k - 1


def compile_all(tmp, mode):
    H = [165379487209065, 115901460998505, 1099494850815][mode]
    s = (D.parent / "single/headers/probe.hpp").read_text()
    s = s.replace("(U(1) << 48) - 1", f"{H}ULL").replace(
        "S[i] |= bit(h);", "S[i] |= bit(h)&ALL;"
    )
    assert "bit(h)&ALL" in s and f"ALL = {H}ULL" in s
    (tmp / "probe.hpp").write_text(s)
    original = D.parent / "singleton"
    u = (original / "tile.hpp").read_text()
    (tmp / "tile.hpp").write_text(
        '#include "pieces.hpp"\nnamespace singles{\n' + u[u.index("struct Sites") :]
    )
    (tmp / "filter.cpp").write_bytes((original / "filter.cpp").read_bytes())
    for k in ["hop", "filter"]:
        src = tmp if k == "filter" else D
        run(
            [
                "c++",
                "-std=c++17",
                "-O3",
                "-I",
                tmp,
                "-I",
                D,
                src / f"{k}.cpp",
                "-o",
                tmp / k,
            ],
            check=True,
        )


def first(tmp, i, key):
    name = f"d{i}{key}"
    src = tmp / f"{key}.txt"
    tables = tmp / f"{name}.in"
    if key[0] in "bc":
        out = tmp / f"{name}x.out"
        with src.open() as f, out.open("w") as h:
            run(
                [
                    tmp / "hop",
                    tables,
                    "2" if key[-1] == "a" else "-1",
                    "1" if key[0] == "b" else "2",
                ],
                stdin=f,
                stdout=h,
                check=True,
            )
        src = out
    return src


schedule = [(1, 100, 30, 16), (2, 138, 90, 36), (3, 166, 245, 61), (4, 189, 670, 90)]


def check(tmp, i, key, at=0, stop=4):
    name = f"d{i}{key}"
    src = tmp / f"{name}p{at - 1}.out" if at else first(tmp, i, key)
    tables = tmp / f"{name}.in"
    for j in range(at, stop):
        if not src.stat().st_size:
            break
        out = tmp / f"{name}p{j}.out"
        with src.open() as f, out.open("w") as h:
            run(
                [tmp / "filter", tables, *map(str, schedule[j]), "20000000"],
                stdin=f,
                stdout=h,
                check=True,
            )
        src = out
    return src


def setup(tmp, i):
    sources(tmp)
    compile_all(tmp, i)


if __name__ == "__main__":
    for i in map(int, sys.argv[1]):
        tmp = D / f"q{i}"
        for k in sys.argv[2].split(","):
            if k == "init":
                setup(tmp, i)
            else:
                check(tmp, i, k, *map(int, sys.argv[3:]))
