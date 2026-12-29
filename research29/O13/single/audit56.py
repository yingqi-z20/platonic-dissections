"""Compare the replay to the original splits, including the bridge from ac to ad."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from counts import rank
from generate import cones
from sample import records
from verifyhigh import phases

D = Path(__file__).resolve().parent
R = D / "replay56"


def check(folder, manifest):
    for line in manifest.read_text().splitlines():
        expected, name = line.split()
        assert sha256((folder / name).read_bytes()).hexdigest() == expected, name


def verify():
    check(R, R / "verify.sha256")
    assert (D / "red.out").read_bytes() == (R / "red.out").read_bytes()
    regions = {i for i, q in enumerate(cones()) if rank(q) >= 5}
    assert len(regions) == 2448
    logs = []
    for p in range(3):
        lines = (R / f"base{p}.log").read_text().splitlines()
        first = lines[0].split()
        assert first == ["start", str(p), "3", str(sum(i % 3 == p for i in regions))]
        assert [r.split()[0] for r in lines[1:]] == [t[0] for t in phases[:-1]]
        logs.append({s.split()[0]: s.split()[1:] for s in lines[1:]})
    print("input cones", len(regions), "reduced orientation hash matches")
    for tag, *_ in phases[:-1]:
        groups = [[] for _ in range(3)]
        sizes = Counter()
        for j in range(4):
            if tag == "i":
                with (D / f"i{j}.log").open() as f:
                    for line in f:
                        i, k, _, _, m, _, _ = line.split()
                        i = int(i)
                        if i in regions and int(m):
                            groups[i % 3].append(i)
                            sizes[i % 3] += int(m)
                continue
            with (D / f"{tag}{j}.out").open("rb") as f:
                for line in f:
                    i = int(line.split(None, 1)[0])
                    if i not in regions:
                        continue
                    a, k, *x = map(int, line.split())
                    assert len(x) == k * 9 + 1 + x[9 * k]
                    groups[i % 3].append(line)
                    sizes[i % 3] += x[9 * k]
        for p, data in enumerate(groups):
            n, m, h, _ = logs[p][tag]
            assert (int(n), int(m)) == (len(data), sizes[p]), (
                tag,
                p,
                n,
                m,
                len(data),
                sizes[p],
            )
            if tag != "i":
                assert sha256(b"".join(data)).hexdigest() == h, (tag, p)
            if tag == "ac":
                assert b"".join(data) == (R / f"ac{p}.out").read_bytes()
        print(
            tag,
            sum(map(len, groups)),
            sum(sizes.values()),
            "counts" if tag == "i" else "counts and sha256",
        )
    results = []
    for folder in [D, D / "remote18"]:
        check(folder, D / "remote18.sha256")
    for j in range(4):
        name = f"ad{j}.log"
        rows = [s.split()[:-1] for s in (D / name).read_text().splitlines()]
        remote = [
            s.split()[:-1] for s in (D / "remote18" / name).read_text().splitlines()
        ]
        assert rows == remote
        with (D / f"ac{j}.out").open() as f:
            inp = list(records(f))
        with (D / f"ad{j}.out").open() as f:
            out = iter(list(records(f)))
        for (i, r, w), line in zip(inp, rows, strict=True):
            assert (i, len(r)) == tuple(map(int, line[:2]))
            if int(line[4]) == 0:
                continue
            x, s, u = next(out)
            assert i == x and r == s and len(u) == int(line[4]) and set(u) <= set(w)
            if i in regions:
                results.append((i, u))
        assert next(out, None) is None
    assert (len(results), sum(len(u) for i, u in results)) == (9, 10)
    print(
        "ad previous local and remote runs: output hashes, input rows and all log columns except time match"
    )
    print("ad high ranks only", len(results), sum(len(u) for i, u in results), results)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify()
