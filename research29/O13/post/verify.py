"""Rebuild the post-translation edge tables and the O13 corner test."""

from hashlib import sha256
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from time import monotonic

D = Path(__file__).resolve().parent
# k, b, number of histograms, vertex feasible, count walk feasible,
# number with vertex tags, orientation/tag combinations, exact walk feasible.
expected = [
    (13, 2, 18456, 18456, 585, 1177, 11959312, 35308),
    (13, 3, 24608, 24608, 749, 1476, 8842688, 1366),
    (13, 4, 19082, 19082, 53, 87, 131584, 168),
    (19, 3, 14515, 2095, 0, 0, 0, 0),
]


def verify(tmp):
    assert {
        k: [
            (k - b, b)
            for d in [1, 2, 4, 8]
            for b in range(2, 2 * d + 1)
            if 4 * d <= k - b <= 6 * d
        ]
        for k in (13, 17, 19)
    } == {13: [(11, 2), (10, 3), (9, 4)], 17: [], 19: [(17, 2), (16, 3)]}
    for key in ("edge", "plain"):
        run(
            ["c++", "-std=c++17", "-O3", str(D / (key + ".cpp")), "-o", str(tmp / key)],
            check=True,
        )
    total = walk = 0
    for k, b, nx, nv, nc, nt, na, nw in expected:
        label = b if k == 13 else k
        result = run([tmp / "edge", str(k), str(b)], capture_output=True, check=True)
        fields = result.stderr.decode().splitlines()[-1].split()
        assert fields[0] == "done"
        assert list(map(int, fields[1:5] + fields[6:8])) == [k, b, nx, nv, nc, nt]
        rows = [list(map(int, s.split())) for s in result.stdout.splitlines()]
        assert len(rows) == nc and sum(t[1] for t in rows) == nt
        assert len(set(t[0] for t in rows)) == nc
        if nc:
            assert result.stdout == (D / f"ac{label}.out").read_bytes()
        else:
            assert not result.stdout
        print(
            "edge",
            *fields[1:-1],
            "sha256",
            sha256(result.stdout).hexdigest(),
            flush=True,
        )
        if k == 13:
            proof = run(
                [tmp / "plain", str(b)],
                input=result.stdout,
                capture_output=True,
                check=True,
            )
            fields = proof.stderr.decode().splitlines()[-1].split()
            assert fields[0] == "complete"
            assert list(map(int, fields[1:6])) == [b, nc, na, nw, 0]
            assert not proof.stdout
            print("corner", *fields[1:6], flush=True)
            total += na
            walk += nw
    print("O13 total, exact walk, square", total, walk, 0)
    print("all post-translation checks passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    start = monotonic()
    with TemporaryDirectory(dir=D) as w:
        verify(Path(w))
    print("seconds", round(monotonic() - start, 2))
