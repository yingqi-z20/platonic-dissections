from pathlib import Path
from subprocess import run, PIPE
from tempfile import TemporaryDirectory
from time import monotonic
from quotient import readtab, systems, stats
from modp import prepare

D = Path(__file__).resolve().parent


def check(w):
    run(
        [
            "c++",
            "-std=c++17",
            "-O3",
            str(D.parent / "c2" / "bins.cpp"),
            "-o",
            str(w / "bins"),
        ],
        check=True,
    )
    with open(w / "bins.out", "w") as f:
        q = run([str(w / "bins")], stdout=f, stderr=PIPE, check=True, text=True)
        print(q.stderr.strip(), flush=True)
    with open(w / "bins.out") as src, open(w / "modp.in", "w") as dst:
        prepare(src, dst)
    with open(w / "modp.in") as src:
        tables = readtab(src)
    assert len(tables) == 26548
    stats.clear()
    for i, V in enumerate(tables):
        for B in systems(V):
            raise AssertionError((i, V, B))
        if (i + 1) % 5000 == 0:
            print("checked", i + 1, flush=True)
    print("checked", len(tables), "no nonzero projection")
    print("visits", stats.pop("visits"))
    print("dimensions after first moments", sorted(stats.items()))
    assert sum(stats.values()) == len(tables)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    t = monotonic()
    with TemporaryDirectory(dir=D) as tmp:
        check(Path(tmp))
    print("seconds", round(monotonic() - t, 2))
