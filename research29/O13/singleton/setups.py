from pathlib import Path
from subprocess import run
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "three"))
from vertex import triple
from localize import opposite, adjacent, build


def order(a, b):
    return (a + b, a + b, 0, 0, 0, 0, b, b, 0)


def regions(tmp):
    f, g, h = order(1, 0), order(1, 1), order(0, 1)
    with (tmp / "l.txt").open("w") as out:
        for i, r in enumerate([[f, g], [g], [g, h]]):
            print(i, len(r), *sum(r, ()), -1, file=out)
    for key, fn, n in [("a", adjacent, 192), ("o", opposite, 7511)]:
        with (tmp / f"{key}.txt").open("w") as out:
            for i, r in enumerate(fn()):
                v = [x[:3] + x[6:] + x[3:6] for x in r]
                print(i, len(v), *sum(v, ()), -1, file=out)
            assert i == n - 1
    triple(tmp)


def inventory(tmp, mode):
    run(
        ["c++", "-std=c++17", "-O3", D / "vertex.cpp", "-o", tmp / "vertex"], check=True
    )
    run([tmp / "vertex", str(mode), tmp / f"s{mode}"], check=True)


def prepare(tmp, mode, fast=False):
    tmp.mkdir(exist_ok=True)
    if not fast:
        regions(tmp)
        inventory(tmp, mode)
    if not (tmp / "probe.hpp").exists():
        if tmp == D / f"q{mode}" and (D.parent / f"three/q{mode}/probe.hpp").exists():
            (tmp / "probe.hpp").write_bytes(
                (D.parent / f"three/q{mode}/probe.hpp").read_bytes()
            )
        else:
            build(tmp, mode)
    run(
        ["c++", "-std=c++17", "-O3", "-I", tmp, D / "filter.cpp", "-o", tmp / "filter"],
        check=True,
    )


def first(tmp, mode, key, tests, limit=2000000, at=0):
    base = f"s{mode}{key}"
    tables = tmp / f"{base}.in"
    if not tables.exists():
        return
    src = tmp / (("t" + key[1] if len(key) > 1 else key) + ".txt")
    if key in ("a", "o") and (tmp / f"{base}x.out").exists():
        src = tmp / f"{base}x.out"
    for i, t in enumerate(tests):
        if not src.stat().st_size:
            break
        dst = tmp / f"{base}p{i}.out"
        if i >= at:
            with src.open() as f, dst.open("w") as h:
                run(
                    [tmp / "filter", tables, *map(str, t), str(limit)],
                    stdin=f,
                    stdout=h,
                    check=True,
                )
        src = dst
    return src


schedules = [(1, 100, 30, 16), (2, 130, 90, 36), (3, 163, 280, 70), (4, 201, 960, 80)]
if __name__ == "__main__":
    mode = int(sys.argv[1])
    tmp = D / f"q{mode}"
    if len(sys.argv) == 2:
        prepare(tmp, mode)
    else:
        for key in sys.argv[2].split(","):
            first(
                tmp, mode, key, schedules[: int(sys.argv[3])], *map(int, sys.argv[4:])
            )


def hops(tmp, mode):
    run(
        ["c++", "-std=c++17", "-O3", "-I", tmp, D / "hop.cpp", "-o", tmp / "hop"],
        check=True,
    )
    for key, u in [("a", "2"), ("o", "-1")]:
        table = tmp / f"s{mode}{key}.in"
        with (
            (tmp / f"{key}.txt").open() as f,
            (tmp / f"s{mode}{key}x.out").open("w") as h,
        ):
            run([tmp / "hop", table, u], stdin=f, stdout=h, check=True)
