from ratios import *
from io import StringIO
from subprocess import run, PIPE
from tempfile import TemporaryDirectory
from collections import Counter
import time


def matches():
    triples = []
    for x, y, z in product(range(9), repeat=3):
        if 8 * x + 3 * y + 2 * z != 48:
            continue
        for u in (1, 2, 4):
            for indices in combinations_with_replacement(range(6), 3):
                b = Counter(indices)
                for pair in combinations_with_replacement(range(6), 2):
                    c = Counter(pair)
                    if all(
                        8 == (x * 8 // u if i < u else 0) + y * b[i] + z * c[i]
                        for i in range(6)
                    ):
                        triples.append(
                            (
                                (x, y, z),
                                u,
                                tuple(sorted(b.values())) if y else (),
                                tuple(sorted(c.values())),
                            )
                        )
                        if x == 4 and y == 4:
                            assert b[pair[0]] == 1
    return sorted(set(triples))


from itertools import combinations_with_replacement


def build(tmp):
    for name, src in [("screen", D.parent / "duo"), ("inventory", D)]:
        run(
            [
                "c++",
                "-std=c++17",
                "-O3",
                str(src / (name + ".cpp")),
                "-o",
                str(tmp / name),
            ],
            check=True,
        )


def data(letter):
    f = StringIO()
    print(*initial(), file=f)
    for i, ac, k, S in generate(letter):
        print(
            letter + str(i),
            ac,
            k,
            len(S),
            *(w for z in S for v in z for w in v),
            file=f,
        )
    return f.getvalue()


def invoke(exe, s, *args):
    q = run(
        [str(exe), *map(str, args)],
        input=s,
        text=True,
        stdout=PIPE,
        stderr=PIPE,
        check=True,
    )
    if q.stderr:
        print(q.stderr.rstrip(), flush=True)
    L = list(parse(StringIO(q.stdout)))
    print(
        exe.name,
        args,
        "regions",
        len(L),
        "pairs",
        sum(len(T) for n, a, T, R in L),
        flush=True,
    )
    return L, q.stdout


def equal(tmp):
    print("ordinary profiles", matches(), flush=True)
    assert {(x, u) for x, u, b, c in matches()} == {
        ((1, 8, 8), 1),
        ((2, 8, 4), 2),
        ((4, 0, 8), 4),
        ((4, 4, 2), 4),
    }
    L, s = invoke(tmp / "inventory", data("e"))
    for d, l, c in [(1, 100, 26), (2, 132, 40)]:
        L, s = invoke(tmp / "screen", s, d, l, c)
    for n, a, T, R in L:
        for S in T:
            assert evaluate(S, R) == [], (n, S)
            print("all ratios fail", n, S, flush=True)
    print("three active groups excluded", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    t = time.monotonic()
    with TemporaryDirectory(dir=D) as path:
        tmp = Path(path)
        build(tmp)
        equal(tmp)
    print("seconds", round(time.monotonic() - t, 2))
