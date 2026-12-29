"""Stream the 48-orientation checks and compare every output to its spectrum."""

from pathlib import Path
from subprocess import run
from time import monotonic
import sys

prams = [
    ("gate", 2, 184, 182),
    ("gate", 3, 150, 520),
    ("branch", 3, 185, 1100, 28, 46),
    ("deeper", 4, 173, 2700, 40, 85),
    ("clip", 4, 230, 5200, 76, 145),
    ("clip", 5, 175, 8500, 93, 186),
    ("clip", 6, 201, 23000, 95, 275),
]


def rec(line):
    a = list(map(int, line.split()))
    count = a[2 + 9 * a[1]]
    ids = a[3 + 9 * a[1] :]
    assert ids == sorted(set(ids)) and len(ids) == count
    return a[0], a[1], a[: 2 + 9 * a[1]], ids


def one(tmp, j, step, t0):
    src = tmp / ("rB.in" if not j else f"a{j - 1}.out")
    out = tmp / f"a{j}.out"
    log = tmp / f"a{j}.log"
    key, d, c, n, *params = step
    cmd = [
        tmp / key,
        tmp / "tables",
        str(d),
        str(c),
        str(n),
        "0",
        "7504",
        *map(str, params or ["next"]),
    ]
    with src.open() as f, out.open("w") as h, log.open("w") as l:
        run(cmd, stdin=f, stdout=h, stderr=l, check=True)
    r = total = nt = kept = 0
    with src.open() as f, out.open() as h, log.open() as l:
        for a, b in zip(f, l, strict=True):
            i, k, Y, W = rec(a)
            u, v, m, q, z, track, sec = b.split()
            assert int(u) == i and int(v) == k
            nt += 1
            total += len(W)
            if int(z):
                r += 1
                i1, k1, Y1, W1 = rec(next(h))
                assert Y == Y1 and len(W1) == int(z) and set(W1) <= set(W)
                kept += len(W1)
            assert track == f"{kept}/{total}"
        assert next(h, None) is None
    print(j, *step, nt, total, "to", r, kept, round(monotonic() - t0, 2), flush=True)
    return kept


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    wd = Path(__file__).resolve().parent / "wide"
    t = monotonic()
    for j, q in enumerate(prams):
        if sys.argv[1:] and j < int(sys.argv[1]):
            continue
        if one(wd, j, q, t) == 0:
            break
