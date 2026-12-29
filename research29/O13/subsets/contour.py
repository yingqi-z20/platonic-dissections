from edge import lines
from wide import make, D, run
from itertools import product


def edge(tmp, names):
    records = [
        [
            int(x.split()[0])
            for x in (tmp / ("max" + str(k) + ".txt")).read_text().splitlines()
        ]
        for k in names
    ]
    with (tmp / "tableE").open("w") as f:
        print(len(records[0]) * len(records[1]) * len(records[2]), file=f)
        for t in product(*records):
            print(*t, file=f)
    with (tmp / "rays").open("w") as f:
        for x in lines():
            print(len(x), *sum(x, ()), file=f)
    for j, (d, c, n) in enumerate(
        [(1, 100, 30), (2, 148, 86), (3, 165, 180), (4, 195, 800)]
    ):
        args = [tmp / "border", tmp / "tableE", tmp / "rays", str(d), str(c), str(n)]
        if j:
            args.append(tmp / f"e{names[0]}-{j - 1}.out")
        out = tmp / f"e{names[0]}-{j}.out"
        with out.open("w") as f:
            run(args, stdout=f, check=True)
        if not out.stat().st_size:
            return 0
    return len(out.read_text().splitlines())


def create(tmp):
    make(tmp, ["border"])
    for src in ("full", "eight"):
        run(
            ["c++", "-std=c++17", "-O3", D / (src + ".cpp"), "-o", tmp / src],
            check=True,
        )
    run([tmp / "full"], cwd=tmp, check=True)
    run([tmp / "full", "2"], cwd=tmp, check=True)
    with (tmp / "max8.txt").open("w") as f:
        run([tmp / "eight"], check=True, stdout=f)
    for family in [(8, 3, 2), (-6, 4, 3)]:
        n = edge(tmp, family)
        print("remaining", family, n, flush=True)
        assert n == 0


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    tmp = D / "contour"
    tmp.mkdir(exist_ok=True)
    create(tmp)
