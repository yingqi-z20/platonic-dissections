"""A4 case, from-scratch check including the single-source case."""

from verify import *
from normal import tables, emit_table
import sys
from io import StringIO

sys.path.insert(0, str(D.parent / "single"))
from augment import augment
from generate import cones
from sample import records, save


def angular(tmp, Z, limit):
    args = [str(tmp / limit[0]), str(tmp / "tables"), *map(str, limit[1:4])]
    first = len(limit) == 4 and Z[0][2] is None
    if not first:
        args += ["0", "7504", *(map(str, limit[4:]) if len(limit) > 4 else ["next"])]
    raw = StringIO()
    for i, R, V in Z:
        if first:
            print(i, len(R), *sum(R, ()), file=raw)
        else:
            save(i, R, V, raw)
    p = run(args, text=True, input=raw.getvalue(), stdout=PIPE, stderr=PIPE, check=True)
    out = list(records(StringIO(p.stdout)))
    n = 0
    for (i, R, S), s in zip(Z, p.stderr.splitlines(), strict=True):
        a, k, m, b, c, _, _ = s.split()
        assert int(a) == i and int(k) == len(R)
        if int(c):
            j, R1, S1 = out[n]
            n += 1
            assert i == j and R == R1 and len(S1) == int(c)
            assert set(S1) <= set(range(496) if first else S)
    assert n == len(out)
    print(*limit, len(out), sum(len(w) for i, q, w in out), flush=True)
    return out


def single(tmp, W):
    for mode in ("gate", "branch", "deeper"):
        compile_gates(tmp, mode)
    augment(tmp)
    run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            "-I",
            str(D.parent / "single"),
            str(tmp / "clip.cpp"),
            "-o",
            str(tmp / "clip"),
        ],
        check=True,
    )
    S = tables(open(tmp / "vertex.out"), 4, W)
    assert len(S) == 496
    with open(tmp / "tables", "w") as f:
        emit_table(f, S, 4)
    Z = [(i, R, None) for i, R in enumerate(cones())]
    assert len(Z) == 7504
    for stage in [
        ("gate", 1, 115, 25),
        ("gate", 2, 233, 180),
        ("gate", 3, 158, 590),
        ("branch", 3, 240, 1500, 30, 75),
        ("branch", 4, 182, 2600, 66, 140),
        ("deeper", 4, 206, 3360, 65, 180),
        ("deeper", 5, 228, 18000, 90, 350),
        ("clip", 5, 235, 24100, 105, 2400),
    ]:
        Z = angular(tmp, Z, stage)
        if not Z:
            break
    assert not Z
    print("O13 A4 all three-position tables OK", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    start = time.monotonic()
    with TemporaryDirectory(dir=D) as folder:
        t = Path(folder)
        W, high = setup(t)
        first(t, W, high)
        single(t, W)
    print("seconds", round(time.monotonic() - start, 2), flush=True)
