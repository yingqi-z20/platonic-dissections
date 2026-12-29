"""Replay the three-source, two-source, and collinear-edge cases in H of order 24."""

from vertex import D, run, sys, start, check
from pairs import handle, parse
from tempfile import TemporaryDirectory
from time import monotonic
from pathlib import Path

expected = [
    (708848, 26836, 27208, 161411, 478342, 419138, 582, 552, 436, 368),
    (916232, 53912, 57008, 148309, 646936, 525692, 823, 756, 936, 536),
    (994004, 68096, 74020, 81534, 535341, 453322, 0, 0, 0, 0),
]


def compile_all(tmp):
    for x in ["inventory", "compact", "dominance", "aperture", "jets", "sieve"]:
        src = D.parent / "mixed" if x == "compact" else D
        run(["c++", "-std=c++17", "-O3", src / (x + ".cpp"), "-o", tmp / x], check=True)


def catalog(tmp, mode):
    a, b, c = [tmp / f"{key}{mode}.txt" for key in ["i", "d", "mx"]]
    with a.open("w") as f:
        run([tmp / "inventory", str(mode), "0", "999"], stdout=f, check=True)
    for x, y, key in [(a, b, "compact"), (b, c, "dominance")]:
        with x.open() as f, y.open("w") as h:
            run([tmp / key, str(mode)], stdin=f, stdout=h, check=True)
    root = f"cx6{mode}"
    with c.open() as f:
        run([tmp / "aperture", str(mode), tmp / root], stdin=f, check=True)
    for key, n in zip(
        ["s", "o", "a", "l0", "l1", "l2", "t0", "t1", "t2", "t3"],
        expected[mode],
        strict=True,
    ):
        with (tmp / (root + key + ".in")).open() as f:
            assert sum(1 for _ in f) == n


def replay(tmp, mode):
    wd = tmp / f"q{mode}"
    start(wd, mode)
    results = check(wd, mode)
    assert results.pop("a") == [1, 8, 1][mode] and all(n == 0 for n in results.values())
    handle(wd, mode, tmp / "jets")
    out = (wd / "pair.out").read_text()
    if mode == 1:
        assert sum(len(ids) for i, r, ids in parse(out)) == 2
        from last import prove

        prove(wd)
    else:
        assert not out
    print("edge and multiple-source branches all empty", mode, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    t = monotonic()
    with TemporaryDirectory(dir=D) as path:
        tmp = Path(path)
        compile_all(tmp)
        for mode in map(int, sys.argv[1:] or [0, 1, 2]):
            catalog(tmp, mode)
            replay(tmp, mode)
            print("seconds", round(monotonic() - t, 1), flush=True)
