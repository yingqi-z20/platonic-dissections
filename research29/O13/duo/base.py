from pathlib import Path
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "certificate"))
from geometry import *


def tables4():
    choices = []
    for C in combinations(range(48), 2):
        g = P[C[1]][I[C[0]]]
        if P[g][g] != 0:
            choices.append(C)
    for A in groups():
        if len(A) != 8:
            continue
        for B in cosets(3):
            if min(left(g, B) for g in A) != B:
                continue
            stab = [g for g in A if left(g, B) == B]
            p = parity(A + B)
            for C in choices:
                if (p ^ parity(C)).bit_count() != 3:
                    continue
                if min(left(g, C) for g in stab) != C:
                    continue
                assert len(closure((P[C[1]][I[C[0]]],))) == 4
                yield A, B, C


def ordinary4(ac):
    for A, B, C in tables4():
        R = {ev(g, 1) for g in A}
        if (
            len(R) == 4
            and R.isdisjoint({ev(g, ac) for g in C})
            and len({ev(g, ac) for g in C}) == 2
        ):
            yield A, B, C
