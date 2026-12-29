from pathlib import Path
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "double"))
from forms import *


def cones():
    for R in opposite():
        out = [(0, 0, 0) + tuple(-v for v in t[:3]) + t[6:] for t in R]
        if all(r[3:6] == r[6:] for r in out):
            continue
        yield out


def base():
    return list(div643(4))


if __name__ == "__main__":
    from collections import Counter

    V = list(cones())
    print(len(V), Counter(map(len, V)), file=sys.stderr)
    for i, R in enumerate(V):
        print(i, len(R), *sum(R, ()))
