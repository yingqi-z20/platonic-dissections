from samplea import *
from deepen import deep


def parts(L):
    for n, a, T, R in L:
        if n == "a2":
            assert all(
                r[2] == r[5] == r[8] == 0
                and all(r[j] + r[j + 1] == 0 for j in (0, 3, 6))
                for r in R
            )
            continue
        for i, V in enumerate(cut(R)):
            yield n + "x" + str(i), a, T, V


def refine(L, exe, out):
    t = monotonic()
    dst = []
    for p, a, W, R in parts(L):
        X = deep([(p, a, W, R)], exe, [(1, 100, 20, False), (2, 123, 45, False)])
        dst.extend(X)
        print(
            "progress",
            p,
            len(W),
            len(X),
            sum(len(T) for n, a, T, R in X),
            round(monotonic() - t, 3),
            flush=True,
        )
        if out:
            write(out, X)
            out.flush()
    return dst


if __name__ == "__main__":
    with open("a3.out", "w") as out:
        L = refine(parse(open("a2.out")), D.parent / "duo" / "screen", out)
    print([(n, len(T)) for n, a, T, R in L])
