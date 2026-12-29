from local import D, compile_local, run, TemporaryDirectory, Path, PIPE, sys
from time import monotonic


def lines():
    for mid in range(3):

        def ray(s, t):
            Y = [(0, 0, 0), (s + t, s + t, 0)]
            Y.insert(mid, (s, s, 0))
            return sum(Y, ())

        a, b, c = ray(0, 1), ray(1, 1), ray(1, 0)
        yield [a, b]
        yield [b]
        yield [b, c]


def edge(tmp, mode, start):
    raw = run(
        [tmp / "pure", str(mode), "0"], check=True, stdout=PIPE, text=True
    ).stdout.splitlines()
    count = int(raw[0].split()[2])
    assert len(raw) == count + 1
    with (tmp / "edge.txt").open("w") as f:
        for l in raw[1:]:
            print(6, 4, 3, l, file=f)
    src = (
        (D.parent / "a4/trial.cpp")
        .read_text()
        .replace("pop(ALL) == 12", "pop(ALL) == 24")
    )
    (tmp / "trial.cpp").write_text(src)
    run(
        ["c++", "-O3", "-std=c++17", tmp / "trial.cpp", "-o", tmp / "trial"], check=True
    )
    data = "".join(
        " ".join(map(str, (i, 0, 0, len(r), *sum(r, ())))) + "\n"
        for i in range(count)
        for r in lines()
    )
    for d, g, b in [(1, 100, 30), (2, 145, 75), (3, 176, 135), (4, 175, 600)]:
        proc = run(
            [tmp / "trial", tmp / "edge.txt", str(d), str(g), str(b)],
            input=data,
            check=True,
            text=True,
            stdout=PIPE,
            stderr=PIPE,
        )
        data = proc.stdout
        (tmp / f"edge{d}.out").write_text(data)
        print(
            "edge",
            mode,
            proc.stderr.splitlines()[-1],
            round(monotonic() - start, 3),
            flush=True,
        )
        if not data:
            break
    return data


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    start = monotonic()
    for key in sys.argv[1:] or ["0", "1", "2"]:
        q = D / f"edge{key}"
        q.mkdir(exist_ok=True)
        run(["c++", "-O3", "-std=c++17", D / "pure.cpp", "-o", q / "pure"], check=True)
        compile_local(q, int(key), [])
        print("pending", len(edge(q, int(key), start).splitlines()), flush=True)
