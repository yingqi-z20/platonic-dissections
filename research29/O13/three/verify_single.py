"""Rebuild the H24 single-source input and test all retained pairs in each lane."""

import hashlib
from tempfile import TemporaryDirectory
from pathlib import Path
from proof import compile_all, catalog
from steps import make, one, tests, D, sys, run
from generate import cones

counts = [(310041, 56999497), (420600, 221329823), (398372, 48596135)]


def new_rays(base):
    with (base / "r.in").open("w") as f:
        for i, r in enumerate(cones()):
            print(i, len(r), *sum(r, ()), file=f)
    assert i == 7503


def hash_file(path):
    buf = hashlib.sha256()
    with path.open("rb") as f:
        for x in iter(lambda: f.read(2**18), b""):
            buf.update(x)
    return buf.hexdigest()


def initial(base, i):
    catalog(base, i)
    work = base / f"q{i}"
    work.mkdir(exist_ok=True)
    a = base / f"cx6{i}s.in"
    b = base / f"pre{i}.txt"
    with a.open() as f, b.open("w") as h, (work / "prep.log").open("w") as l:
        run(
            [base / "sieve", str(i), base / "r.in", "1100000", "write"],
            stdin=f,
            stdout=h,
            stderr=l,
            check=True,
        )
    report = [
        x.split()
        for x in (work / "prep.log").read_text().splitlines()
        if " first " in x
    ][-1]
    assert tuple(map(int, report[5:7])) == counts[i]
    print(report, flush=True)
    for line in (D / f"pre{i}.sha256").read_text().splitlines():
        val, path = line.split()
        assert hash_file(base / path) == val
        print(path, val, flush=True)
    return work


def verify(base, i, stop):
    work = initial(base, i)
    if not stop:
        return
    make(work, i, list(dict.fromkeys(k[0] for k in tests[:stop])))
    one(work, i, tests, 0, stop)
    for j in range(stop):
        new = work / f"lane{j}.txt"
        if not new.exists():
            break
        digest = hash_file(new)
        print("stage", i, j, digest, flush=True)
        old = D / f"q{i}" / new.name
        if old.exists():
            assert hash_file(old) == digest


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    modes = map(int, sys.argv[1] if len(sys.argv) > 1 else "012")
    stop = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    assert 0 <= stop <= 6
    with TemporaryDirectory(dir=D) as name:
        base = Path(name)
        new_rays(base)
        compile_all(base)
        for i in modes:
            verify(base, i, stop)
