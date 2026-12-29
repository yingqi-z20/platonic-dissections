import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "single"))
import os

os.chdir(D.parent / "single")
from collections import defaultdict
from direct import *
from audit23 import audit23


def model(s=7825):
    A, B, C, H, n, b, c = info(s)
    sets = (A, B, C)
    U = sorted({right(H, h) for h in range(48)})
    assert len(U) == 4
    blocks = []
    for r, output in enumerate(U):
        slots = []
        for L in sets:
            sub = {}
            for h in range(48):
                Y = right(L, h)
                if Y[0] in output:
                    assert set(Y) <= set(output)
                    sub.setdefault(Y, []).append(h)
            for K in sorted(sub):
                slots.append((K, sub[K]))
        assert list(len(X) for X, Z in slots) == [6, 6, 4, 4, 4, 3, 3, 3, 3]
        assert all(len(X) == len(Z) for X, Z in slots)
        states = [
            m
            for m in range(512)
            if sorted(y for j, (X, Z) in enumerate(slots) if m >> j & 1 for y in X)
            == list(output)
        ]
        assert len(states) == 5
        blocks.append((slots, states))
    return blocks


def header(f, s=7825):
    for slots, states in model(s):
        print(*states, file=f)
        for X, Z in slots:
            print(*Z, file=f)


def pilots(f):
    import math

    with redirect_stdout(StringIO()):
        groups = audit23()
        original = audit22()
    maps = defaultdict(list)
    for i, R, S, W in original:
        from narrow import reducepair

        Y, Z = reducepair(R, W, cap=27)
        maps[i, tuple(Y)] = Z
    header(f)
    for b, L in enumerate(groups):
        for j, (i, Y, S) in enumerate(L):
            Z = maps[i, tuple(Y)]
            # select a sample broadly inside the chosen halfspace
            ok = []
            for z in Z:
                r = arithmetic(Y, z)
                n, t, Q = report([r], 7825)
                u = Q[0][1] - Q[0][0]
                v = 2 * Q[2][1] - Q[2][0]
                if min(u, v) >= 0 and (u - v) * (1 - 2 * b) <= 0:
                    ok.append(z)
            v = sample(ok or Z)
            v = tuple(x + Fraction(1, 10000) for x in v)
            r = arithmetic(Y, v)
            p = [-round(x * 100000) for x in r[3:]]
            print(i, b, j, *p, file=f)


if __name__ == "__main__":
    pilots(sys.stdout)
