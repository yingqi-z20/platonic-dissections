from pathlib import Path
import sys
from subprocess import run
from time import monotonic

D = Path(__file__).resolve().parent
S = D.parent / "single"
sys.path.insert(0, str(D.parent / "double"))
from forms import opposite, adjacent

sys.path.insert(0, str(D.parent / "subsets"))
from edge import lines


def build(tmp, mode):
    H = [165379487209065, 115901460998505, 1099494850815][mode]
    ph = (
        (S / "headers/probe.hpp")
        .read_text()
        .replace("(U(1) << 48) - 1", f"{H}ULL")
        .replace("S[i] |= bit(h);", "S[i] |= bit(h)&ALL;")
        .replace("using U = uint64_t;", "using U = __uint128_t;")
        .replace(
            "return __builtin_ctzll(x);",
            "return uint64_t(x)?__builtin_ctzll(uint64_t(x)):64+__builtin_ctzll(uint64_t(x>>64));",
        )
        .replace(
            "return __builtin_popcountll(x);",
            "return __builtin_popcountll(uint64_t(x))+__builtin_popcountll(uint64_t(x>>64));",
        )
    )
    assert "bit(h)&ALL" in ph and f"ALL = {H}ULL" in ph
    (tmp / "probe.hpp").write_text(ph)
    ch = (
        (S / "headers/consistency.hpp")
        .read_text()
        .replace("int c[3][48];", "int c[3][48]{};")
        .replace(
            "U s = w.b[i]->slot[h];",
            "if(!(bit(h)&ALL))continue; U s = w.b[i]->slot[h];",
        )
        .replace("N < 64", "N < 72")
        .replace("[64]", "[72]")
    )
    assert "bit(h)&ALL" in ch and "N < 72" in ch
    (tmp / "consistency.hpp").write_text(ch)
    for key in ["scan", "seed"]:
        run(
            [
                "c++",
                "-O3",
                "-std=c++17",
                "-I",
                tmp,
                D / (key + ".cpp"),
                "-o",
                tmp / key,
            ],
            check=True,
        )


def prepare(tmp):
    for k, fn, num in [("o", opposite, 7511), ("a", adjacent, 192)] + [
        (f"l{i}", lambda i=i: list(lines())[i * 3 : i * 3 + 3], 3) for i in range(3)
    ]:
        Y = list(fn())
        assert len(Y) == num
        with (tmp / (k + ".txt")).open("w") as f:
            for i, T in enumerate(Y):
                print(i, len(T), *sum(T, ()), -1, file=f)


def unit(tmp, root, branch, limits, at=0):
    name = root + branch
    input0 = tmp / (branch + ".txt")
    tab = tmp.parent / (name + ".in")
    if branch in ("o", "a"):
        full = input0
        input0 = tmp / (name + "x.out")
        if at == 0:
            with full.open() as f, input0.open("w") as h:
                run(
                    [tmp / "seed", tab, str(-1 if branch == "o" else 2)],
                    check=True,
                    stdin=f,
                    stdout=h,
                )
    dst = input0
    for i, (d, l, b) in enumerate(limits):
        if i < at:
            continue
        src = input0 if i == 0 else tmp / f"{name}{i - 1}.out"
        if not src.stat().st_size:
            return src
        dst = tmp / f"{name}{i}.out"
        args = [
            tmp / "scan",
            tab,
            str({"o": -1, "a": 2}.get(branch, 0)),
            str(d),
            str(l),
            str(b),
        ]
        if i or branch in ("o", "a"):
            args.append("use")
        with src.open() as f, dst.open("w") as h:
            run(args, stdin=f, stdout=h, check=True)
    return dst


linechecks = [(1, 100, 30), (2, 148, 95), (3, 184, 345), (4, 240, 1100), (5, 190, 4000)]
mainchecks = [
    (1, 100, 45),
    (2, 130, 60),
    (2, 201, 160),
    (3, 149, 245),
    (3, 190, 580),
    (4, 183, 1500),
]
if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    where = D / "r0"
    where.mkdir(exist_ok=True)
    prepare(where)
    for mode in map(int, sys.argv[1:] or [0, 1, 2]):
        tmp = D / f"r{mode}"
        tmp.mkdir(exist_ok=True)
        build(tmp, mode)
        if mode:
            for p in where.glob("*.txt"):
                (tmp / p.name).write_bytes(p.read_bytes())
        for k in (7, 5):
            for branch in ("l0", "l1", "l2", "a", "o"):
                unit(
                    tmp,
                    f"cx{k}{mode}",
                    branch,
                    linechecks if branch[0] == "l" else mainchecks,
                )
