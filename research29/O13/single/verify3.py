"""Rerun all rank-three tests from the 31,744 orientation tables."""

from verify import *
from counts import rank
from fan import fan
from generate import lin, zero, apply, I, ev
from sat import wall
from itertools import product
from math import gcd
import time


def prepare(tmp, modes):
    for mode in modes:
        run(
            ["c++", "-std=c++17", "-O3", str(D / f"{mode}.cpp"), "-o", str(tmp / mode)],
            check=True,
        )


def stage(tmp, L, mode, *limits, table="red.out"):
    L = list(L)
    data = StringIO()
    for i, R, S in L:
        print(i, len(R), *sum(R, ()), len(S), *S, file=data)
    p = run(
        [
            str(tmp / mode),
            str(tmp / table),
            *map(str, limits[:3]),
            "0",
            "1000000",
            *(map(str, limits[3:]) if len(limits) > 3 else ["next"]),
        ],
        text=True,
        check=True,
        input=data.getvalue(),
        stdout=PIPE,
        stderr=PIPE,
    )
    result = list(parse(StringIO(p.stdout)))
    lines = p.stderr.splitlines()
    assert len(lines) == len(L)
    n = 0
    for (i, R, S), s in zip(L, lines):
        a, k, m, b, c, _, _ = s.split()
        assert int(a) == i and int(k) == len(R)
        if int(c):
            j, R1, S1 = result[n]
            n += 1
            assert i == j and R == R1 and len(S1) == int(c) and set(S1) <= set(S)
    assert n == len(result)
    print(
        mode,
        *limits,
        "remaining",
        len(result),
        sum(len(S) for _, _, S in result),
        flush=True,
    )
    return result


def point(t):
    return (0, 0, 0, -t - 1, -t + 1, -2, -1, 1, 0)


def side_check(T):
    # L>10, 2*N > 2.6 L. Shift the base by infinitesimal (-1,1,1)
    # and choose a smaller generic perturbation inside this open sign cell.
    small = point(0)
    big = (0, 0, 0, -1, -1, 0, 0, 0, 0)

    def check(q, must):
        for j, (a, b) in enumerate(zip(wall(q[:3]), wall(q[3:]))):
            # front: a*L+b < 0 for j=0, <=0 otherwise
            if must:
                if a > 0 or 10 * a + b > 0 or (j == 0 and a == b == 0):
                    return False
                # rear: a*L+b >= -2.6 L
                if a < -2 or 10 * a + b < -26:
                    return False
            elif a >= 0 and (
                10 * a + b > 0 or a > 0 and 10 * a + b == 0 or j == 0 and a == b == 0
            ):
                return False
        return True

    macro = [zero, (-2, 0, 0), (-1, 1, 0), (-1, -1, 0), (-1, 0, 1), (-1, 0, -1)]
    pts = [
        m + r
        for m in macro
        for r in product(range(-3, 4), repeat=3)
        if sum(r) % 2 == 0 and check(m + r, True)
    ]
    shifts = [
        [apply(h, big[j : j + 3]) + apply(h, small[j : j + 3]) for h in range(48)]
        for j in (0, 3, 6)
    ]
    n = 0
    labels = {}
    rows = []
    for q in pts:
        row = []
        for i in range(3):
            V = []
            for h in range(48):
                p = lin(q, shifts[i][h], -1)
                if (p, h) not in labels:
                    take = all(check(lin(p, shifts[j][h]), False) for j in range(3))
                    n += take
                    labels[p, h] = n if take else 0
                V.append(labels[p, h])
            row.append(V)
        rows.append(row)
    for backend in ["cadical195", "glucose4"]:
        result = test(rows, T, backend, 100000)
        print("side", len(pts), n, backend, result, flush=True)
        assert result is False


def run3(tmp):
    T = create(tmp)
    prepare(tmp, ["gate", "branch"])
    L = [(i, R, None) for i, R in enumerate(cones()) if rank(R) == 3]
    assert len(L) == 1775
    print("rank 3", Counter(len(R) for _, R, _ in L), flush=True)
    L = sweep(tmp, L, 1, 120, 100, True)
    L = sweep(tmp, L, 2, 117, 260)
    L = stage(tmp, L, "gate", 2, 242, 310)
    L = stage(tmp, L, "gate", 3, 139, 610)
    L = stage(tmp, L, "branch", 3, 226, 2200, 32, 45)
    L = stage(tmp, L, "branch", 4, 182, 2700, 66, 126)
    L = stage(tmp, fan(L), "branch", 3, 207, 1250, 40, 70)
    L = stage(tmp, L, "branch", 4, 232, 3000, 48, 110)

    def points(L):
        finish(tmp, [x for x in L if len(x[1]) == 1], T)
        return [x for x in L if len(x[1]) > 1]

    L = stage(tmp, points(L), "branch", 5, 174, 10700, 66, 200)
    L = points([(i, list(dict.fromkeys(R)), S) for i, R, S in L])
    L = stage(tmp, split(L), "branch", 5, 238, 6200, 32, 100)
    L = stage(tmp, split(points(L)), "branch", 6, 254, 13500, 36, 100)
    assert L == [(7196, [point(6), (0, 0, 0, -1, -1, 0, 0, 0, 0)], [7825])]
    L = [
        (t, R, [7825])
        for t in range(7, 11)
        for R in ([point(t)], [point(t - 1), point(t)])
    ]
    assert not stage(tmp, L, "branch", 6, 254, 13500, 36, 100)
    side_check(T[7825])
    print("O13 6+4+3 single-source rank-three cones OK", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    start = time.monotonic()
    with TemporaryDirectory(dir=D) as folder:
        run3(Path(folder))
    print("seconds", round(time.monotonic() - start, 2), flush=True)
