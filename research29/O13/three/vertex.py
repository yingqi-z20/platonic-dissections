from pathlib import Path
import sys
from subprocess import run
from time import monotonic

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "mixed"))
from localize import build, prepare, mainchecks, linechecks, unit


def triple(tmp):
    for i in range(4):

        def ray(a, b):
            if i == 0:
                return (1, 0, 0, 0, 1, 0, 0, 0, 1)
            A, B, C = (a, -a, 0), (-b, -b, 0), (0, 0, 0)
            return [None, A + B + C, A + C + B, C + A + B][i]

        a, b, c = ray(1, 0), ray(1, 1), ray(0, 1)
        with (tmp / f"t{i}.txt").open("w") as f:
            for j, V in enumerate([[b]] if not i else [[a, b], [b], [b, c]]):
                print(j, len(V), *sum(V, ()), -1, file=f)


def start(tmp, mode):
    tmp.mkdir(exist_ok=True)
    build(tmp, mode)
    prepare(tmp)
    triple(tmp)
    run(
        ["c++", "-std=c++17", "-O3", "-I", tmp, D / "stream.cpp", "-o", tmp / "stream"],
        check=True,
    )


def many(tmp, root, branch, limits):
    tag = root + branch
    tab = tmp.parent / f"{tag}.in"
    seed = tmp / f"{tag}.in"
    cur = tmp / f"{tag}0.out"
    with (tmp / f"{branch}.txt").open() as f, cur.open("w") as h:
        run(
            [tmp / "stream", tab, seed, *map(str, limits[0])],
            stdin=f,
            stdout=h,
            check=True,
        )
    for i, n in enumerate(limits[1:], 1):
        if not cur.stat().st_size:
            break
        src = cur
        cur = tmp / f"{tag}{i}.out"
        with src.open() as f, cur.open("w") as h:
            run(
                [tmp / "scan", seed, "0", *map(str, n), "use"],
                stdin=f,
                stdout=h,
                check=True,
            )
    return cur


def check(tmp, mode, args=None):
    root = f"cx6{mode}"
    status = {}
    for branch in args or ["t0", "t1", "t2", "t3", "a", "o", "l0", "l1", "l2"]:
        if len(branch) == 1:
            dst = unit(tmp, root, branch, mainchecks)
        else:
            dst = many(tmp, root, branch, linechecks)
        status[branch] = len(dst.read_text().splitlines())
        print("left", root + branch, status[branch], flush=True)
    return status


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    for mode in map(int, sys.argv[1:] or [0, 1, 2]):
        tmp = D / f"q{mode}"
        start(tmp, mode)
        check(tmp, mode)
