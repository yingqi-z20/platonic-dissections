"""Fresh O13 common-axis check when c=1. Python standard library and C++17."""

from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from collections import Counter
from time import monotonic
from gaps import allcases, key
from labels import check_edges, zero_coarse, write_cases
from roots import order, rows, equations
from heights import scan, fits
from angular import test

ROOT = Path(__file__).resolve().parent


def records(geometry, f):
    for line in f:
        j, m, b, e, r, *v = map(int, line.split())
        assert len(v) == (m + e) * 3 and r > 0
        assert geometry[j][:2] == (m, b)
        W = tuple(zip(v[::3], v[1::3], v[2::3]))
        assert W[-1][1:] == (1, 1)
        assert sum(p + q for _, p, q in W) == 13 and sum(p - q for _, p, q in W) == r
        assert all((p + q == 1) == bool(b >> i & 1) for i, (_, p, q) in enumerate(W))
        C = Counter()
        for y, p, q in W:
            for u, s, t in W:
                C[(y - u) % 13] += p * s - q * t
        assert len(C) == 13 and set(C.values()) == {r}
        yield j, geometry[j], W


def verify(geometry, raw):
    keep = []
    for T in raw:
        j, (m, b, U), W = T
        z = [p - q for y, p, q in W[:m] if p != q]
        if all(p == q for y, p, q in W[m:]) and z[0] * z[-1] < 0:
            continue
        keep.append(T)
    print("weights before/after endpoint signs", len(raw), len(keep), flush=True)
    angular = set()
    final = set()
    total = Counter()
    special = Counter()
    nt = 0
    for T in keep:
        j, (m, b, U), W = T
        a = tuple(p + q for y, p, q in W[:m])
        M = equations(T, rows(U, T))
        # Residue zero contains no positive off-diagonal pair in this branch.
        if any(c > 0 for c in M[0].values()):
            assert len(U) == 1
            angular.add((a, tuple(key(U, 0, k) for k in range(m))))
            nt += 1
            continue
        # Count actual pairs, before collecting equal linear forms.
        for i, (x, p, q) in enumerate(W):
            for y, s, t in W[:i]:
                if x == y:
                    assert p * s <= q * t
        assert len(M[0]) <= 1
        assert order(U, T)[0].size() == 1
        strong = a[:2] == (2, 1) or a[-2:] == (1, 2)
        if not strong:
            assert (
                3 in (a[0], a[-1])
                or any(p + q == 3 for y, p, q in W[m:])
                or a[:3] == (2, 2, 1)
                or a[-3:] == (1, 2, 2)
            )
        for h, g, z, ok in scan(T):
            if not fits(U, z[:m]):
                continue
            total["tested"] += 1
            if not ok:
                continue
            total["divides"] += 1
            if 40 * h * h <= g * g or strong and 20 * h * h <= g * g:
                continue
            special[h, g] += 1
            A = tuple((abs(x - z[0]),) for x in z[:m])
            final.add((a, A))
    print("special residue zero", nt, "patterns", len(angular), flush=True)
    print(
        "root order checks",
        len(keep) - nt,
        total,
        "after angles",
        special,
        "patterns",
        len(final),
        flush=True,
    )
    print("direction minors (patterns, supports, linear systems)", flush=True)
    for V in [angular, final]:
        c = [0, 0]
        for a, A in sorted(V):
            f = test(a, A)
            for i, k in enumerate(f):
                c[i] += k
        print(len(V), *c, flush=True)
    print("O13 c=1, all heights with a singleton excluded", flush=True)


def main(tmp):
    geometry = []
    for m, b, Ulist in allcases():
        for U in Ulist:
            geometry.append((m, b, U))
    print(
        "positive gap cones",
        len(geometry),
        Counter((m, len(U)) for m, b, U in geometry),
        flush=True,
    )
    check_edges(geometry)
    zero_coarse()
    with open(tmp / "in", "w") as f:
        write_cases(geometry, f)
    run(
        ["c++", "-std=c++17", "-O3", str(ROOT / "lb.cpp"), "-o", str(tmp / "lb")],
        check=True,
    )
    with open(tmp / "in") as src, open(tmp / "out", "w") as dst:
        run([str(tmp / "lb")], stdin=src, stdout=dst, check=True)
    with open(tmp / "out") as f:
        raw = list(records(geometry, f))
    verify(geometry, raw)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    t = monotonic()
    with TemporaryDirectory(dir=ROOT) as folder:
        main(Path(folder))
    print("seconds", round(monotonic() - t, 1))
