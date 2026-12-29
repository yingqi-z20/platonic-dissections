from localize import *
from forms import orders, normray
from io import StringIO
from subprocess import PIPE


def split(stream):
    for line in stream:
        Y = list(map(int, line.split()))
        j, k = Y[:2]
        R = [Y[i : i + 9] for i in range(2, 9 * k + 2, 9)]
        assert k <= 5
        for p in orders(k):
            Q = [
                normray(
                    tuple(
                        sum(x[u] for x, i in zip(R, p, strict=True) if i >= z)
                        for u in range(9)
                    )
                )
                for z in range(max(p) + 1)
            ]
            yield " ".join(map(str, [j, len(Q), *sum(Q, ()), *Y[9 * k + 2 :]])) + "\n"


def rounds(tmp, name, data, limits):
    b = -1 if name[-1] == "o" else 2
    f = tmp.parent / (name + ".in")
    for cmd in limits:
        if not data:
            break
        if cmd == "s":
            data = "".join(split(StringIO(data)))
        else:
            data = run(
                [tmp / "scan", f, str(b), *map(str, cmd), "use"],
                check=True,
                input=data,
                text=True,
                stdout=PIPE,
            ).stdout
    return data


if __name__ == "__main__":
    for name in sys.argv[1:]:
        tmp = D / ("r" + name[3])
        seed = tmp / (name + "5.out")
        if not seed.exists() or not seed.stat().st_size:
            continue
        data = rounds(
            tmp,
            name,
            seed.read_text(),
            [
                "s",
                (3, 181, 290),
                (4, 160, 620),
                (4, 218, 2300),
                "s",
                (4, 203, 610),
                (5, 192, 6500),
            ],
        )
        print("left", name, len(data.splitlines()), flush=True)
        (tmp / (name + "p.out")).write_text(data)
