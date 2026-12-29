from ratios import *
from io import StringIO
from subprocess import run, PIPE
from time import monotonic
from random import Random


def ordered(r):
    for p in product(range(len(r)), repeat=len(r)):
        if set(p) != set(range(max(p) + 1)):
            continue
        yield [
            tuple(sum(x[k] for x, i in zip(r, p) if i >= j) for k in range(9))
            for j in range(max(p) + 1)
        ]


def cut(r):
    u = [t for t in r if not t[2]]
    other = [t for t in r if t[2]]
    for v in ordered(u):
        yield v + other


def probe(n, W, R, m=100):
    T = Random(17).sample(W, min(m, len(W)))
    W0 = list((n + "x" + str(j), 2, T, V) for j, V in enumerate(cut(R)))
    for d, a, b in [(0, 100, 1), (1, 100, 14), (2, 120, 36)]:
        inp = StringIO()
        write(inp, W0)
        t = monotonic()
        p = run(
            [str(D.parent / "duo" / "screen"), str(d), str(a), str(b)],
            text=True,
            input=inp.getvalue(),
            stdout=PIPE,
            check=True,
        )
        W0 = list(parse(StringIO(p.stdout)))
        print(
            n,
            d,
            round(monotonic() - t, 2),
            len(W0),
            sum(len(T) for _, _, T, _ in W0),
            [(u, len(t)) for u, _, t, _ in W0],
            flush=True,
        )


if __name__ == "__main__":
    for n, a, W, R in parse(open("a2.out")):
        if n in ("a4", "a12"):
            probe(n, W, R)
