from forms import *
from io import StringIO
from subprocess import run, PIPE
from tempfile import TemporaryDirectory
from orbit import check


def ordered(r):
    for p in orders(len(r)):
        yield [
            normray(tuple(sum(x[k] for x, i in zip(r, p) if i >= j) for k in range(9)))
            for j in range(max(p) + 1)
        ]


def parse(stream):
    for line in stream:
        name, a, n, m = line.split()
        assert m == "1"
        W = [tuple(map(int, next(stream).split())) for _ in range(int(n))]
        k, *V = map(int, next(stream).split())
        assert len(V) == k * 9
        yield name, int(a), W, [tuple(V[9 * i : 9 * i + 9]) for i in range(k)]


def report(tag, L):
    print(tag, len(L), sum(len(w) for _, _, w, _ in L), flush=True)


def output(L, f):
    for n, a, W, R in L:
        print(n, a, len(W), 1, file=f)
        for s in W:
            print(*s, file=f)
        print(len(R), *sum(R, ()), file=f)


def screen(L, exe, *args):
    mem = StringIO()
    output(L, mem)
    out = run(
        [str(exe), *map(str, args)],
        input=mem.getvalue(),
        text=True,
        stdout=PIPE,
        check=True,
    )
    result = list(parse(StringIO(out.stdout)))
    report((exe.name, args), result)
    return result


def split(L):
    V = [
        (n + "_" + str(j), a, W, R1)
        for n, a, W, R in L
        for j, R1 in enumerate(ordered(R))
    ]
    report("weak order", V)
    return V


def test_o(tmp):
    L = jobs(-1)
    report("initial", L)
    L = screen(L, tmp / "screen", 1, 100, 34)
    L = screen(L, tmp / "screen", 2, 120, 45)
    L = screen(L, tmp / "reduce")
    for args in [(2, 165, 250), (3, 112, 32), (3, 145, 100)]:
        L = screen(L, tmp / "screen", *args)
    L = screen(split(L), tmp / "screen", 3, 140, 50)
    assert not L
    print("O13 6+4+3 opposite sources OK", flush=True)


def test_a(tmp):
    L = jobs(2)
    report("initial", L)
    L = screen(L, tmp / "reduce")
    for args in [
        (1, 120, 50),
        (2, 135, 100),
        (3, 112, 32),
        (3, 145, 100),
        (3, 200, 340),
        (3, 265, 1500),
        (4, 120, 50),
    ]:
        L = screen(L, tmp / "screen", *args)
    L = screen(split(L), tmp / "screen", 3, 178, 54)
    L = screen(L, tmp / "screen", 4, 138, 75)
    low = [q for q in L if len(q[3]) <= 2]
    L = [q for q in L if len(q[3]) > 2]
    report("one or two rays", low)
    report("at least three rays", L)
    for args in [(3, 200, 260), (4, 162, 180)]:
        L = screen(L, tmp / "screen", *args)
    for first, second in [
        ((3, 190, 145), (4, 174, 200)),
        ((3, 210, 255), (4, 184, 300)),
    ]:
        L = screen(split(L), tmp / "screen", *first)
        L = screen(L, tmp / "screen", *second)
    assert not L
    from satcomp import verify_low

    verify_low(tmp / "emit", low)
    print("O13 6+4+3 perpendicular sources OK", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions required")
    assert check((6, 4, 3)) == [((4, 0, 8), (3, 0, 3)), ((8, 0, 0), (6, 0, 0))]
    with TemporaryDirectory(dir=D) as td:
        tmp = Path(td)
        for src in (
            D / "reduce.cpp",
            D.parent / "certificate" / "screen.cpp",
            D / "emit.cpp",
        ):
            run(
                ["c++", "-O3", "-std=c++17", str(src), "-o", str(tmp / src.stem)],
                check=True,
            )
        if "a" not in sys.argv:
            test_o(tmp)
        if "o" not in sys.argv:
            test_a(tmp)
