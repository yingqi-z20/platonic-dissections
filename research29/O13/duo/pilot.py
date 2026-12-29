from base import tables4, ordinary4, D
from verify import (
    screen,
    flat,
    alladj,
    allopp,
    alleq,
    line,
    report,
    refine,
    cut,
    second,
    branch,
)
import sys


def start(t):
    if t == "a":
        return flat("a", 2, ordinary4(2), alladj())
    if t == "o":
        return flat("o", -1, ordinary4(-1), allopp())
    if t == "e":
        return flat("e", 0, tables4(), alleq())
    if t == "l":
        T = list(tables4())
        return sum([flat(f"line{m}-", 0, T, line(m)) for m in range(3)], [])
    raise ValueError


def write(t, L):
    with open(D / (t + ".out"), "w") as f:
        for n, a, w, r in L:
            print(n, a, len(w), 1, file=f)
            for s in w:
                print(*s, file=f)
            print(len(r), *sum(r, ()), file=f)


def trial(t):
    L = start(t)
    report(t, L)
    for d, a, c in [(0, 100, 1), (1, 100, 17), (2, 132, 37)]:
        L = screen(D / "screen", d, a, c)(L)
        write(t + str(d), L)
        if not L:
            break


if __name__ == "__main__":
    for t in sys.argv[1:]:
        trial(t)
