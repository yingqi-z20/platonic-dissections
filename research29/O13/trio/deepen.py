from ratios import *
from io import StringIO
from subprocess import run, PIPE


def finer(L):
    for n, a, T, R in L:
        if len(R) == 1:
            yield n, a, T, R
            continue
        assert len(R) == 2
        z = tuple(u + v for u, v in zip(*R))
        for j, v in enumerate(([z], [z, R[0]], [z, R[1]])):
            yield n + chr(97 + j), a, T, v


def deep(L, exe, limits, record=None):
    for d, l, c, cut in limits:
        data = StringIO()
        write(data, finer(L) if cut else L)
        p = run(
            [str(exe), str(d), str(l), str(c)],
            input=data.getvalue(),
            text=True,
            stdout=PIPE,
            check=True,
        )
        L = list(parse(StringIO(p.stdout)))
        if record:
            Path(record + str(d) + ".out").write_text(p.stdout)
        print(
            d,
            l,
            c,
            cut,
            len(L),
            sum(len(w) for n, a, w, r in L),
            [(n, len(w)) for n, a, w, r in L[:15]],
            flush=True,
        )
        if not L:
            break
    return L


if __name__ == "__main__":
    L = list(parse(open("l2.out")))
    deep(
        L,
        D.parent / "duo" / "screen",
        [(3, 125, 65, False), (3, 132, 100, True), (4, 150, 200, False)],
        "m",
    )


def finish(L):
    from sat import check as grid, test, cone_network
    from fractions import Fraction

    for name, a, w, R in L:
        if len(R) == 1:
            assert R[0][::3] == (0, 3, 2)
            rows = grid(R, 4, Fraction(13, 3))
        else:
            rows = cone_network(R, 4, 120)
        for backend in ("cadical195", "glucose4"):
            for S in w:
                if test(rows, S, backend, 0) is not False:
                    raise RuntimeError((name, S, backend))
            print(name, len(rows), backend, len(w), "UNSAT", flush=True)
